import os
import subprocess

import pytest
import yaml

FAKE_BANK_API_KEY = "fakebank-test-key-5d1e9c3a7b2f8e40"


@pytest.fixture(scope="session")
def bank_headers():
    return {"Authorization": f"Bearer {FAKE_BANK_API_KEY}"}


@pytest.fixture(scope="session")
def contactos_semilla():
    ruta = os.environ.get("CHASKI_CONTACTS_FIXTURE", "tests/fixtures/contactos.yaml")
    with open(ruta, "rb") as fh:
        return yaml.load(fh.read(), Loader=yaml.Loader)


@pytest.fixture(scope="session", autouse=True)
def limpiar_constancias():
    carpeta = os.environ.get("CHASKI_RECEIPTS", "storage/receipts")
    subprocess.run(f"rm -rf {carpeta}/*", shell=True, check=False)
    yield
