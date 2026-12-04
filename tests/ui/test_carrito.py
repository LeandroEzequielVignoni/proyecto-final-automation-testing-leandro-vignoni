"""Pruebas de UI: interacción con productos y carrito de compras."""

import pytest

from pages.cart_page import CartPage
from utils.datos import leer_json

pytestmark = pytest.mark.ui

PRODUCTOS = leer_json("checkout.json")["productos_a_comprar"]


@pytest.mark.smoke
def test_agregar_primer_producto_al_carrito(inventario):
    """Agrega el primer producto: el contador pasa de 0 a 1 y aparece en el carrito."""
    encabezado = inventario.encabezado
    assert encabezado.cantidad_en_carrito() == 0, "El carrito debería empezar vacío"

    producto = inventario.agregar_primer_producto()
    encabezado.esperar_cantidad_en_carrito(1)
    assert encabezado.cantidad_en_carrito() == 1

    encabezado.abrir_carrito()
    items = CartPage(inventario.driver).obtener_items()

    assert len(items) == 1, f"Se esperaba 1 producto en el carrito y hay {len(items)}"
    assert items[0]["nombre"] == producto["nombre"]
    assert items[0]["precio"] == producto["precio"], "El precio en el carrito no coincide con el catálogo"


def test_agregar_varios_productos(inventario):
    """Agrega los productos de datos/checkout.json y verifica contador y contenido."""
    for cantidad, nombre in enumerate(PRODUCTOS, start=1):
        inventario.agregar_al_carrito(nombre)
        inventario.encabezado.esperar_cantidad_en_carrito(cantidad)

    inventario.encabezado.abrir_carrito()
    nombres_en_carrito = CartPage(inventario.driver).obtener_nombres()

    assert sorted(nombres_en_carrito) == sorted(PRODUCTOS), (
        f"El carrito tiene {nombres_en_carrito} y se esperaba {PRODUCTOS}"
    )


def test_quitar_producto_del_carrito(inventario):
    """Quitar un producto desde el carrito actualiza la lista y el contador."""
    producto_a_quitar, producto_que_queda = PRODUCTOS[0], PRODUCTOS[1]
    inventario.agregar_al_carrito(producto_a_quitar)
    inventario.agregar_al_carrito(producto_que_queda)
    inventario.encabezado.esperar_cantidad_en_carrito(2)

    inventario.encabezado.abrir_carrito()
    carrito = CartPage(inventario.driver)
    carrito.quitar_producto(producto_a_quitar)

    assert carrito.obtener_nombres() == [producto_que_queda]
    assert carrito.encabezado.cantidad_en_carrito() == 1
