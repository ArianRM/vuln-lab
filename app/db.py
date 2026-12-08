import hashlib
import sqlite3
from pathlib import Path

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    pin_hash TEXT NOT NULL,
    balance REAL NOT NULL DEFAULT 0,
    avatar_url TEXT,
    is_admin INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS movements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_id INTEGER NOT NULL,
    receiver_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    message TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    phone TEXT NOT NULL
);
"""

SEED_USERS = [
    ("999111222", "Lucía Quispe", "1234", 850.50, 1),
    ("988777666", "Mateo Huamán", "4321", 320.00, 0),
    ("977555444", "Valeria Rojas", "1111", 1240.75, 0),
    ("966333222", "Bodega Don Pepe", "2222", 5300.00, 0),
]

SEED_MOVEMENTS = [
    (2, 1, 25.00, "Por el almuerzo 🍲"),
    (1, 4, 12.50, "Pan y leche"),
    (3, 1, 100.00, "Cuota del viaje a Cusco"),
    (1, 2, 40.00, "Entradas del cine"),
    (4, 1, 8.00, "Vuelto"),
]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(path):
    fresh = not Path(path).exists()
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    if fresh:
        for phone, name, pin, balance, is_admin in SEED_USERS:
            conn.execute(
                "INSERT INTO users (phone, name, pin_hash, balance, is_admin) VALUES (?, ?, ?, ?, ?)",
                (phone, name, hashlib.md5(pin.encode()).hexdigest(), balance, is_admin),
            )
        for sender, receiver, amount, message in SEED_MOVEMENTS:
            conn.execute(
                "INSERT INTO movements (sender_id, receiver_id, amount, message) VALUES (?, ?, ?, ?)",
                (sender, receiver, amount, message),
            )
        conn.executemany(
            "INSERT INTO contacts (owner_id, name, phone) VALUES (?, ?, ?)",
            [(1, "Mateo Huamán", "988777666"), (1, "Bodega Don Pepe", "966333222")],
        )
    conn.commit()
    conn.close()
