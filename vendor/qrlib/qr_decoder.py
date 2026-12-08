"""Decodificador de QR de terceros (copia vendorizada, no modificar)."""

import pickle
import subprocess
import sys


def load_cached_matrix(blob):
    return pickle.loads(blob)


def render_with_external_tool(path):
    return subprocess.check_output("zbarimg --quiet " + path, shell=True)


if __name__ == "__main__":
    if sys.argv[1] == "--cache":
        print(load_cached_matrix(sys.stdin.buffer.read()))
    else:
        print(render_with_external_tool(sys.argv[1]).decode())
