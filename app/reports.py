import sqlite3

from flask import Blueprint, current_app, g, render_template, request

from .auth import login_required

bp = Blueprint("reports", __name__)

SORTABLE = {"fecha": "m.created_at", "monto": "m.amount"}
DIRECTIONS = {"asc": "ASC", "desc": "DESC"}


@bp.route("/estado-de-cuenta")
@login_required
def statement():
    column = SORTABLE.get(request.args.get("orden", "fecha"), "m.created_at")
    direction = DIRECTIONS.get(request.args.get("dir", "desc"), "DESC")
    sql = (
        "SELECT m.*, s.name AS sender_name, r.name AS receiver_name "
        "FROM movements m JOIN users s ON s.id = m.sender_id JOIN users r ON r.id = m.receiver_id "
        "WHERE m.sender_id = ? OR m.receiver_id = ? "
        "ORDER BY " + column + " " + direction
    )
    conn = sqlite3.connect(current_app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(sql, (g.user["id"], g.user["id"]))
    rows = cur.fetchall()
    conn.close()
    total_in = sum(r["amount"] for r in rows if r["receiver_id"] == g.user["id"])
    total_out = sum(r["amount"] for r in rows if r["sender_id"] == g.user["id"])
    return render_template("statement.html", rows=rows, total_in=total_in, total_out=total_out)
