import base64
from urllib.parse import urlparse

import requests
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from .auth import login_required
from .db import get_db

bp = Blueprint("profile", __name__)

RATE_HOSTS = {"api.exchangerate.host", "open.er-api.com"}


@bp.route("/perfil", methods=["GET", "POST"])
@login_required
def profile():
    avatar_data = None
    if request.method == "POST":
        avatar_url = request.form.get("avatar_url", "").strip()
        if avatar_url:
            try:
                resp = requests.get(avatar_url, timeout=5)
                ctype = resp.headers.get("Content-Type", "image/png")
                avatar_data = f"data:{ctype};base64,{base64.b64encode(resp.content).decode()}"
                db = get_db()
                db.execute("UPDATE users SET avatar_url = ? WHERE id = ?", (avatar_url, g.user["id"]))
                db.commit()
                flash("Foto actualizada.")
            except requests.RequestException:
                flash("No pudimos descargar esa imagen.")
    return render_template("profile.html", avatar_data=avatar_data)


@bp.route("/tipo-de-cambio")
@login_required
def exchange_rate():
    source = request.args.get("fuente", "https://open.er-api.com/v6/latest/USD")
    parsed = urlparse(source)
    if parsed.scheme != "https" or parsed.hostname not in RATE_HOSTS:
        flash("Fuente de tipo de cambio no permitida.")
        return redirect(url_for("wallet.home"))
    try:
        data = requests.get(source, timeout=5).json()
        rate = data.get("rates", {}).get("PEN")
    except (requests.RequestException, ValueError):
        rate = None
    return render_template("rate.html", rate=rate)
