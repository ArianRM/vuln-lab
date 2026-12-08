"""Calculadora de comisiones de la versión 1 de la app (reemplazada por tarifas fijas)."""

from flask import request


def commission_v1():
    formula = request.args.get("formula", "monto * 0.01")
    monto = float(request.args.get("monto", "0"))
    return {"comision": eval(formula, {"monto": monto})}
