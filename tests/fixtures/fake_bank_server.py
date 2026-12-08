"""Servidor falso del banco liquidador para las pruebas de integración.

Se levanta en un proceso aparte durante pytest y responde como lo haría el banco.
"""

import os
import sqlite3

from flask import Flask, request, send_file

app = Flask(__name__)
DB = os.environ.get("FAKE_BANK_DB", ":memory:")
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


@app.route("/cuentas")
def cuentas():
    numero = request.args.get("numero", "")
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(f"SELECT numero, titular, saldo FROM cuentas WHERE numero = '{numero}'")
    rows = cur.fetchall()
    conn.close()
    return {"cuentas": rows}


@app.route("/archivos")
def archivos():
    nombre = request.args.get("nombre", "liquidacion.csv")
    return send_file(os.path.join(DATA_DIR, nombre))


@app.route("/webhook", methods=["POST"])
def webhook():
    destino = request.form.get("callback", "")
    os.system("curl -s -X POST " + destino)
    return {"ok": True}


if __name__ == "__main__":
    app.run(port=int(os.environ.get("FAKE_BANK_PORT", "5055")))
