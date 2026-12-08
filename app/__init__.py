import os
from pathlib import Path

from flask import Flask

from . import db

BASE_DIR = Path(__file__).resolve().parent.parent


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "chaski-prod-7f3a9c2e1b8d4f6a0e5c9b2d7a1f3e8c"
    app.config["DATABASE"] = os.environ.get("CHASKI_DB", str(BASE_DIR / "instance" / "chaski.db"))
    app.config["RECEIPTS_DIR"] = str(BASE_DIR / "storage" / "receipts")
    app.config["LEGAL_DIR"] = str(BASE_DIR / "storage" / "legal")

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    Path(app.config["RECEIPTS_DIR"]).mkdir(parents=True, exist_ok=True)
    db.init_db(app.config["DATABASE"])
    app.teardown_appcontext(db.close_db)

    from . import admin, auth, contacts, contest, profile, receipts, reports, wallet

    for module in (auth, wallet, receipts, profile, contacts, admin, reports, contest):
        app.register_blueprint(module.bp)

    from .session_restore import restore_session

    app.before_request(restore_session)

    @app.template_filter("soles")
    def soles(value):
        return f"S/ {value:,.2f}"

    return app
