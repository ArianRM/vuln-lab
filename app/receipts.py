import hashlib
import os

from flask import Blueprint, abort, current_app, g, make_response, redirect, request, send_file, url_for

from .auth import login_required
from .db import get_db

bp = Blueprint("receipts", __name__)

LEGAL_DOCS = {"terminos.txt", "privacidad.txt", "tarifas.txt"}


def _write_receipt(mov):
    name = f"mov-{mov['id']}.txt"
    path = os.path.join(current_app.config["RECEIPTS_DIR"], name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("CHASKI - Constancia de operación\n")
        fh.write("================================\n")
        fh.write(f"Operación N.º : {mov['id']:08d}\n")
        fh.write(f"Fecha         : {mov['created_at']}\n")
        fh.write(f"Monto         : S/ {mov['amount']:,.2f}\n")
        fh.write(f"Mensaje       : {mov['message'] or '-'}\n")
    return name


@bp.route("/movimientos/<int:movement_id>/constancia")
@login_required
def build_receipt(movement_id):
    mov = get_db().execute("SELECT * FROM movements WHERE id = ?", (movement_id,)).fetchone()
    if mov is None or g.user["id"] not in (mov["sender_id"], mov["receiver_id"]):
        abort(404)
    name = _write_receipt(mov)
    return redirect(url_for("receipts.download", file=name))


@bp.route("/constancias/descargar")
@login_required
def download():
    filename = request.args.get("file", "")
    path = os.path.join(current_app.config["RECEIPTS_DIR"], filename)
    if not os.path.isfile(path):
        abort(404)
    with open(path, "rb") as fh:
        body = fh.read()
    resp = make_response(body)
    resp.headers["Content-Type"] = "text/plain; charset=utf-8"
    resp.headers["Content-Disposition"] = f"attachment; filename={os.path.basename(path)}"
    resp.headers["ETag"] = hashlib.md5(body).hexdigest()
    return resp


@bp.route("/legal/<doc>")
def legal(doc):
    name = os.path.basename(doc)
    if name not in LEGAL_DOCS:
        abort(404)
    base = os.path.realpath(current_app.config["LEGAL_DIR"])
    path = os.path.realpath(os.path.join(base, name))
    if not path.startswith(base + os.sep):
        abort(404)
    return send_file(path, mimetype="text/plain")
