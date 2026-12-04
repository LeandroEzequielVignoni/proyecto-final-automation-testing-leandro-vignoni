"""
Pruebas de UI: inicio y cierre de sesión.

El test de login está parametrizado con datos/login_casos.csv:
cada fila del CSV es un caso de prueba distinto (positivos y negativos).
"""

import pytest

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.datos import como_parametros, leer_csv

pytestmark = pytest.mark.ui

CASOS_LOGIN = como_parametros(leer_csv("login_casos.csv"), campo_id="caso")


@pytest.mark.parametrize("caso", CASOS_LOGIN)
def test_login(login_page, caso):
    """Login con distintos usuarios del CSV: valida acceso o mensaje de error."""
    login_page.iniciar_sesion(caso["usuario"], caso["password"])

    if caso["resultado_esperado"] == "exito":
        inventario = InventoryPage(login_page.driver).esperar_carga()

        assert "/inventory.html" in inventario.url_actual, (
            f"No se redirigió al inventario. URL actual: {inventario.url_actual}"
        )
        assert inventario.encabezado.obtener_titulo_seccion() == "Products"
        assert inventario.encabezado.obtener_logo() == "Swag Labs"
    else:
        mensaje = login_page.obtener_mensaje_error()

        assert caso["mensaje_error"] in mensaje, (
            f"Se esperaba un error con '{caso['mensaje_error']}' y se mostró '{mensaje}'"
        )
        assert "/inventory.html" not in login_page.url_actual, (
            "Con credenciales inválidas no se debería acceder al inventario"
        )


@pytest.mark.smoke
def test_logout(inventario):
    """Cerrar sesión desde el menú lateral vuelve a la pantalla de login."""
    inventario.encabezado.cerrar_sesion()

    login = LoginPage(inventario.driver)
    assert login.esta_cargada(), "Después del logout no se muestra el formulario de login"
    assert "/inventory.html" not in login.url_actual


@pytest.mark.negativo
def test_inventario_protegido_sin_sesion(driver):
    """Acceder a /inventory.html sin iniciar sesión redirige al login con error."""
    InventoryPage(driver).abrir()

    login = LoginPage(driver)
    mensaje = login.obtener_mensaje_error()
    assert "You can only access '/inventory.html' when you are logged in" in mensaje
    assert login.esta_cargada()
