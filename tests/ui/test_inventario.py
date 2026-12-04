"""Pruebas de UI: navegación y verificación del catálogo de productos."""

import logging

import pytest

from pages.inventory_page import InventoryPage
from utils.datos import obtener_usuario

pytestmark = pytest.mark.ui
logger = logging.getLogger(__name__)


@pytest.mark.smoke
def test_catalogo_y_elementos_de_la_interfaz(inventario):
    """Valida título, productos visibles, menú, filtro, carrito y datos del primer producto."""
    assert inventario.titulo_pestania == "Swag Labs"
    assert inventario.encabezado.obtener_titulo_seccion() == "Products"

    productos = inventario.obtener_productos()
    assert len(productos) > 0, "No hay productos visibles en el catálogo"
    logger.info("Cantidad de productos visibles: %d", len(productos))

    assert inventario.encabezado.menu_visible(), "El botón de menú no está visible"
    assert inventario.filtro_visible(), "El filtro de ordenamiento no está visible"
    assert inventario.encabezado.carrito_visible(), "El ícono del carrito no está visible"

    primero = inventario.obtener_datos_producto(0)
    assert primero["nombre"].strip(), "El primer producto no tiene nombre"
    assert primero["precio"] > 0, "El primer producto no tiene un precio válido"


@pytest.mark.parametrize(
    "orden, descripcion",
    [
        (InventoryPage.ORDEN_NOMBRE_ASC, "nombre A-Z"),
        (InventoryPage.ORDEN_NOMBRE_DESC, "nombre Z-A"),
        (InventoryPage.ORDEN_PRECIO_ASC, "precio menor a mayor"),
        (InventoryPage.ORDEN_PRECIO_DESC, "precio mayor a menor"),
    ],
    ids=["nombre_az", "nombre_za", "precio_asc", "precio_desc"],
)
def test_ordenar_productos(inventario, orden, descripcion):
    """El filtro de orden ordena el catálogo por nombre o por precio."""
    inventario.ordenar_por(orden)

    if orden in (InventoryPage.ORDEN_NOMBRE_ASC, InventoryPage.ORDEN_NOMBRE_DESC):
        valores = inventario.obtener_nombres()
        esperado = sorted(valores, reverse=(orden == InventoryPage.ORDEN_NOMBRE_DESC))
    else:
        valores = inventario.obtener_precios()
        esperado = sorted(valores, reverse=(orden == InventoryPage.ORDEN_PRECIO_DESC))

    logger.info("Orden obtenido (%s): %s", descripcion, valores)
    assert valores == esperado, f"Los productos no quedaron ordenados por {descripcion}"


@pytest.mark.xfail(
    reason="BUG-001: con problem_user todos los productos muestran la misma imagen",
    strict=False,
)
def test_imagenes_distintas_por_producto_problem_user(login_page):
    """Defecto conocido: cada producto debería tener su propia imagen (falla con problem_user)."""
    usuario, password = obtener_usuario("con_problemas")
    inventario = login_page.iniciar_sesion_exitosa(usuario, password)

    imagenes = inventario.obtener_imagenes()
    logger.info("Imágenes de los productos: %s", imagenes)
    assert len(set(imagenes)) == len(imagenes), (
        f"Hay productos que comparten imagen: {len(set(imagenes))} distintas para {len(imagenes)} productos"
    )
