"""Ejemplo mínimo para correr Chaski con tu propia configuración. Cambia los valores antes de usarlo."""

from flask import Flask

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-only-4f8a2c9e7b1d3f6a0c5e"
app.config["DATABASE"] = "instance/chaski.db"
