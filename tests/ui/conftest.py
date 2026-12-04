"""
Fixtures de las pruebas de UI.

Cada test recibe un navegador NUEVO y lo cierra al terminar, por eso las
pruebas son independientes entre sí: si una falla, no afecta a las demás.
"""

import pytest

from pages.login_page import LoginPage
from utils.datos import obtener_usuario
from utils.driver_factory import crear_driver


@pytest.fixture
def driver(request):
    """Navegador nuevo por cada test; se cierra siempre, aunque el test falle."""
    navegador = crear_driver(
        navegador=request.config.getoption("--navegador"),
        headless=request.config.getoption("--headless"),
    )
    yield navegador
    navegador.quit()


@pytest.fixture
def login_page(driver):
    """Página de login ya abierta."""
    return LoginPage(driver).abrir()


@pytest.fixture
def inventario(login_page):
    """Sesión iniciada con el usuario estándar: devuelve la página de inventario."""
    usuario, password = obtener_usuario("estandar")
    return login_page.iniciar_sesion_exitosa(usuario, password)
