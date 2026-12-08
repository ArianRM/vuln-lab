import sqlite3

from flask import Blueprint, current_app, render_template, request

from .auth import login_required

bp = Blueprint("contest", __name__)


@bp.route("/concursos/ranking")
@login_required
def ranking():
    campana = request.args.get("campana", "navidad")
    sql = (
        "SELECT r.name AS name, COUNT(*) AS envios, SUM(m.amount) AS total "
        "FROM movements m JOIN users r ON r.id = m.sender_id "
        f"WHERE m.message LIKE '%{campana}%' "
        "GROUP BY r.id ORDER BY total DESC LIMIT 10"
    )
    conn = sqlite3.connect(current_app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(sql)
    rows = cur.fetchall()
    conn.close()
    return render_template("contest.html", rows=rows, campana=campana)
