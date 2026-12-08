"""Decodificador de QR de terceros (copia vendorizada, no modificar)."""

import pickle
import subprocess


def load_cached_matrix(blob):
    return pickle.loads(blob)


def render_with_external_tool(path):
    return subprocess.check_output("zbarimg --quiet " + path, shell=True)
