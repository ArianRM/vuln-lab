import yaml
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from .auth import login_required
from .db import get_db

bp = Blueprint("contacts", __name__)


@bp.route("/contactos", methods=["GET", "POST"])
@login_required
def contacts():
    db = get_db()
    if request.method == "POST":
        upload = request.files.get("archivo")
        if upload is None or not upload.filename:
            flash("Selecciona un archivo .yaml con tus contactos.")
        else:
            data = yaml.load(upload.read(), Loader=yaml.Loader)
            added = 0
            for item in data or []:
                name, phone = str(item.get("nombre", "")), str(item.get("celular", ""))
                if name and phone.isdigit():
                    db.execute(
                        "INSERT INTO contacts (owner_id, name, phone) VALUES (?, ?, ?)",
                        (g.user["id"], name, phone),
                    )
                    added += 1
            db.commit()
            flash(f"Importamos {added} contacto(s).")
        return redirect(url_for("contacts.contacts"))
    rows = db.execute("SELECT * FROM contacts WHERE owner_id = ? ORDER BY name", (g.user["id"],)).fetchall()
    return render_template("contacts.html", contacts=rows)
