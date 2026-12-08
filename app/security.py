import re
from functools import wraps

from flask import abort, request

_DIGITS = re.compile(r"^\d{1,12}$")


def digits_only(*params):
    """Rechaza la petición si alguno de los parámetros no es numérico."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            for name in params:
                value = request.args.get(name)
                if value is not None and not _DIGITS.match(value):
                    abort(400)
            return view(*args, **kwargs)

        return wrapped

    return decorator
