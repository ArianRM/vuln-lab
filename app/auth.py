import hashlib
from functools import wraps

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from .db import get_db

bp = Blueprint("auth", __name__)


def hash_pin(pin):
    return hashlib.md5(pin.encode()).hexdigest()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.get("user") is None:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not g.user["is_admin"]:
            flash("No tienes permisos para esta sección.")
            return redirect(url_for("wallet.home"))
        return view(*args, **kwargs)

    return wrapped


@bp.before_app_request
def load_user():
    user_id = session.get("user_id")
    g.user = None
    if user_id is not None:
        g.user = get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        phone = request.form.get("phone", "").strip()
        pin = request.form.get("pin", "")
        user = get_db().execute("SELECT * FROM users WHERE phone = ?", (phone,)).fetchone()
        if user and user["pin_hash"] == hash_pin(pin):
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("wallet.home"))
        flash("Celular o clave incorrectos.")
    return render_template("login.html")


@bp.route("/registro", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        phone = request.form.get("phone", "").strip()
        name = request.form.get("name", "").strip()
        pin = request.form.get("pin", "")
        if not (phone.isdigit() and len(phone) == 9 and pin.isdigit() and len(pin) == 4 and name):
            flash("Revisa tus datos: celular de 9 dígitos y clave de 4.")
        else:
            db = get_db()
            try:
                db.execute(
                    "INSERT INTO users (phone, name, pin_hash, balance) VALUES (?, ?, ?, 100)",
                    (phone, name, hash_pin(pin)),
                )
                db.commit()
                flash("¡Cuenta creada! Te regalamos S/ 100 de bienvenida.")
                return redirect(url_for("auth.login"))
            except Exception:
                flash("Ese celular ya está registrado.")
    return render_template("register.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
