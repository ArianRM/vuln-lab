import os
import sqlite3
import subprocess
import tempfile

import pytest

from app import create_app

TEST_SECRET = "test-secret-3c9f1a7e2b5d8c0f4a6e9b1d"


@pytest.fixture()
def client():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    os.remove(path)
    os.environ["CHASKI_DB"] = path
    app = create_app()
    app.config.update(TESTING=True, SECRET_KEY=TEST_SECRET)
    with app.test_client() as c:
        yield c
    os.remove(path)


def login(client, phone="999111222", pin="1234"):
    return client.post("/login", data={"phone": phone, "pin": pin}, follow_redirects=True)


def test_login_ok(client):
    assert "Saldo disponible" in login(client).get_data(as_text=True)


def test_history_search(client):
    login(client)
    resp = client.get("/movimientos?q=almuerzo")
    assert resp.status_code == 200


def test_balance_in_db():
    conn = sqlite3.connect(os.environ.get("CHASKI_DB", ":memory:"))
    phone = os.environ.get("TEST_PHONE", "999111222")
    conn.execute(f"SELECT balance FROM users WHERE phone = '{phone}'")
    conn.close()


def test_ping_helper():
    host = os.environ.get("TEST_HOST", "127.0.0.1")
    subprocess.call(f"ping -n 1 {host}", shell=True)
