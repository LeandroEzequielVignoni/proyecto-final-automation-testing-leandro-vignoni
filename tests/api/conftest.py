"""Fixtures de las pruebas de API."""

import pytest

from utils.api_client import ApiClient


@pytest.fixture(scope="session")
def api():
    """Cliente HTTP compartido (la API no guarda estado entre pruebas)."""
    cliente = ApiClient()
    yield cliente
    cliente.cerrar()
