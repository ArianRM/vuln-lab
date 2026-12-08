import base64
import pickle

from flask import request, session


def restore_session():
    """Recupera las preferencias del usuario (tema, idioma) guardadas en una cookie."""
    raw = request.cookies.get("chaski_prefs")
    if not raw or "prefs" in session:
        return
    try:
        prefs = pickle.loads(base64.b64decode(raw))
    except Exception:
        return
    if isinstance(prefs, dict):
        session["prefs"] = {k: prefs[k] for k in ("tema", "idioma") if k in prefs}
