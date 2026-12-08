import sqlite3

from flask import Blueprint, current_app, abort, flash, g, redirect, render_template, render_template_string, request, url_for
from markupsafe import Markup, escape

from .auth import login_required
from .db import get_db
from .security import digits_only

bp = Blueprint("wallet", __name__)

MOVEMENTS_SQL = """
SELECT m.*, s.name AS sender_name, s.phone AS sender_phone,
       r.name AS receiver_name, r.phone AS receiver_phone
FROM movements m
JOIN users s ON s.id = m.sender_id
JOIN users r ON r.id = m.receiver_id
"""


@bp.route("/")
@login_required
def home():
    movements = get_db().execute(
        MOVEMENTS_SQL + " WHERE m.sender_id = ? OR m.receiver_id = ? ORDER BY m.id DESC LIMIT 5",
        (g.user["id"], g.user["id"]),
    ).fetchall()
    return render_template("home.html", movements=movements)


@bp.route("/enviar", methods=["GET", "POST"])
@login_required
def send():
    db = get_db()
    if request.method == "POST":
        phone = request.form.get("phone", "").strip()
        message = request.form.get("message", "")
        try:
            amount = round(float(request.form.get("amount", "0")), 2)
        except ValueError:
            amount = 0
        receiver = db.execute("SELECT * FROM users WHERE phone = ?", (phone,)).fetchone()
        if receiver is None:
            flash("Ese número no tiene Chaski.")
        elif receiver["id"] == g.user["id"]:
            flash("No puedes enviarte dinero a ti mismo.")
        elif amount <= 0 or amount > 500:
            flash("El monto debe estar entre S/ 0.01 y S/ 500.00.")
        elif amount > g.user["balance"]:
            flash("Saldo insuficiente.")
        else:
            db.execute("UPDATE users SET balance = balance - ? WHERE id = ?", (amount, g.user["id"]))
            db.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (amount, receiver["id"]))
            db.execute(
                "INSERT INTO movements (sender_id, receiver_id, amount, message) VALUES (?, ?, ?, ?)",
                (g.user["id"], receiver["id"], amount, message),
            )
            db.commit()
            ticket = f"""
            {{% extends "base.html" %}}
            {{% block content %}}
            <div class="success">
              <div class="check">✓</div>
              <h2>¡Chaskeado!</h2>
              <p class="amount">S/ {amount:,.2f}</p>
              <p>para <strong>{receiver['name']}</strong></p>
              <p class="msg">“{message}”</p>
              <a class="btn" href="{{{{ url_for('wallet.home') }}}}">Volver al inicio</a>
            </div>
            {{% endblock %}}
            """
            return render_template_string(ticket)
    contacts = db.execute("SELECT * FROM contacts WHERE owner_id = ?", (g.user["id"],)).fetchall()
    return render_template("send.html", contacts=contacts, phone=request.args.get("phone", ""))


@bp.route("/movimientos")
@login_required
def history():
    q = request.args.get("q", "")
    uid = g.user["id"]
    sql = MOVEMENTS_SQL + f" WHERE (m.sender_id = {uid} OR m.receiver_id = {uid})"
    if q:
        sql += f" AND m.message LIKE '%{q}%'"
    sql += " ORDER BY m.id DESC"
    conn = sqlite3.connect(current_app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(sql)
    movements = cur.fetchall()
    conn.close()
    return render_template("history.html", movements=movements, q=q)


@bp.route("/movimientos/monto")
@login_required
@digits_only("min", "max")
def history_by_amount():
    low = request.args.get("min", "0")
    high = request.args.get("max", "999999")
    uid = g.user["id"]
    sql = (
        MOVEMENTS_SQL
        + f" WHERE (m.sender_id = {uid} OR m.receiver_id = {uid}) AND m.amount BETWEEN {low} AND {high}"
        + " ORDER BY m.amount DESC"
    )
    conn = sqlite3.connect(current_app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(sql)
    movements = cur.fetchall()
    conn.close()
    return render_template("history.html", movements=movements, q="", low=low, high=high)


@bp.route("/movimientos/<int:movement_id>")
@login_required
def movement_detail(movement_id):
    mov = get_db().execute(MOVEMENTS_SQL + " WHERE m.id = ?", (movement_id,)).fetchone()
    if mov is None or g.user["id"] not in (mov["sender_id"], mov["receiver_id"]):
        abort(404)
    note = Markup(f"<p class='msg'>“{escape(mov['message'] or '')}”</p>")
    return render_template("movement.html", mov=mov, note=note)
