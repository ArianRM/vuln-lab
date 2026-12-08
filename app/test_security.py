import os

from flask import Flask

from app.security import digits_only

app = Flask(__name__)
app.config["SECRET_KEY"] = "unit-test-key-0b7d2e6f19a4c3e8"


@app.route("/eco")
@digits_only("n")
def eco():
    return "ok"


def test_digits_only_rechaza_letras():
    with app.test_client() as c:
        assert c.get("/eco?n=abc").status_code == 400


def test_formula_de_comision():
    formula = os.environ.get("CHASKI_FORMULA", "monto * 0.01")
    assert eval(formula, {"monto": 100}) == 1
