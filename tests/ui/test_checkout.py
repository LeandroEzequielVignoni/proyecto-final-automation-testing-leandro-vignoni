"""
Pruebas de UI: proceso de compra (checkout).

Datos de prueba en datos/checkout.json (productos, comprador válido y
combinaciones de datos inválidos).
"""

import logging

import pytest

from pages.cart_page import CartPage
from pages.checkout_pages import CheckoutInfoPage
from utils.datos import como_parametros, leer_json

pytestmark = pytest.mark.ui
logger = logging.getLogger(__name__)

DATOS = leer_json("checkout.json")
CASOS_INVALIDOS = como_parametros(DATOS["datos_invalidos"], campo_id="caso")


def _ir_al_checkout_con_productos(inventario, productos):
    """Paso previo común: agrega productos, abre el carrito y entra al checkout."""
    for nombre in productos:
        inventario.agregar_al_carrito(nombre)
    inventario.encabezado.esperar_cantidad_en_carrito(len(productos))
    inventario.encabezado.abrir_carrito()
    carrito = CartPage(inventario.driver)
    carrito.ir_al_checkout()
    return CheckoutInfoPage(inventario.driver)


@pytest.mark.e2e
def test_compra_completa(inventario):
    """Flujo completo: agregar productos, completar datos, validar totales y confirmar la compra."""
    productos = DATOS["productos_a_comprar"]
    comprador = DATOS["comprador_valido"]

    # Precios del catálogo para comparar después con el resumen
    precios_catalogo = dict(zip(inventario.obtener_nombres(), inventario.obtener_precios()))
    subtotal_esperado = round(sum(precios_catalogo[nombre] for nombre in productos), 2)

    datos_envio = _ir_al_checkout_con_productos(inventario, productos)
    datos_envio.completar_datos(comprador["nombre"], comprador["apellido"], comprador["codigo_postal"])
    resumen = datos_envio.continuar_al_resumen()

    # Resumen: mismos productos y totales correctos
    assert sorted(resumen.obtener_nombres()) == sorted(productos)

    subtotal = resumen.obtener_subtotal()
    impuesto = resumen.obtener_impuesto()
    total = resumen.obtener_total()
    logger.info("Subtotal: $%.2f | Impuesto: $%.2f | Total: $%.2f", subtotal, impuesto, total)

    assert subtotal == subtotal_esperado, (
        f"Subtotal ${subtotal} distinto de la suma de precios ${subtotal_esperado}"
    )
    assert total == round(subtotal + impuesto, 2), "El total no es subtotal + impuesto"

    # Confirmación
    confirmacion = resumen.finalizar_compra()
    assert confirmacion.obtener_titulo_confirmacion() == "Thank you for your order!"
    assert confirmacion.encabezado.cantidad_en_carrito() == 0, "El carrito debería quedar vacío"


@pytest.mark.negativo
@pytest.mark.parametrize("caso", CASOS_INVALIDOS)
def test_checkout_con_datos_incompletos(inventario, caso):
    """Caso negativo: el checkout no avanza si falta un dato obligatorio."""
    datos_envio = _ir_al_checkout_con_productos(inventario, DATOS["productos_a_comprar"][:1])
    datos_envio.completar_datos(caso["nombre"], caso["apellido"], caso["codigo_postal"])
    datos_envio.continuar()

    mensaje = datos_envio.obtener_mensaje_error()
    assert caso["error_esperado"] in mensaje, (
        f"Se esperaba '{caso['error_esperado']}' y se mostró '{mensaje}'"
    )
    assert CheckoutInfoPage.RUTA in datos_envio.url_actual, "No debería avanzar al resumen"
