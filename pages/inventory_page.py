"""Página de inventario / catálogo de productos (/inventory.html)."""

import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage
from pages.header_component import HeaderComponent

logger = logging.getLogger(__name__)


class InventoryPage(BasePage):
    RUTA = "inventory.html"

    PRODUCTO = (By.CLASS_NAME, "inventory_item")
    NOMBRE_PRODUCTO = (By.CLASS_NAME, "inventory_item_name")
    PRECIO_PRODUCTO = (By.CLASS_NAME, "inventory_item_price")
    IMAGEN_PRODUCTO = (By.CSS_SELECTOR, "img.inventory_item_img")
    BOTON_PRODUCTO = (By.TAG_NAME, "button")
    FILTRO_ORDEN = (By.CLASS_NAME, "product_sort_container")

    # Opciones del filtro de orden (atributo value del <select>)
    ORDEN_NOMBRE_ASC = "az"
    ORDEN_NOMBRE_DESC = "za"
    ORDEN_PRECIO_ASC = "lohi"
    ORDEN_PRECIO_DESC = "hilo"

    def __init__(self, driver):
        super().__init__(driver)
        self.encabezado = HeaderComponent(driver)

    def esperar_carga(self):
        """Espera la URL del inventario y que se vean los productos."""
        self.esperar_url(self.RUTA)
        self.buscar_todos(self.PRODUCTO)
        logger.info("Página de inventario cargada")
        return self

    # ------------------------------------------------------------------
    # Lectura de productos
    # ------------------------------------------------------------------
    def obtener_productos(self):
        return self.buscar_todos(self.PRODUCTO)

    def obtener_nombres(self):
        return [elemento.text for elemento in self.buscar_todos(self.NOMBRE_PRODUCTO)]

    def obtener_precios(self):
        """Precios como números: "$29.99" -> 29.99."""
        return [
            float(elemento.text.replace("$", ""))
            for elemento in self.buscar_todos(self.PRECIO_PRODUCTO)
        ]

    def obtener_datos_producto(self, indice=0):
        """Devuelve {'nombre': ..., 'precio': ...} del producto en esa posición."""
        producto = self.obtener_productos()[indice]
        datos = {
            "nombre": producto.find_element(*self.NOMBRE_PRODUCTO).text,
            "precio": float(producto.find_element(*self.PRECIO_PRODUCTO).text.replace("$", "")),
        }
        logger.info("Producto #%d: %s - $%.2f", indice + 1, datos["nombre"], datos["precio"])
        return datos

    def obtener_imagenes(self):
        """Devuelve el atributo src de la imagen de cada producto."""
        return [img.get_attribute("src") for img in self.buscar_todos(self.IMAGEN_PRODUCTO)]

    def filtro_visible(self):
        return self.esta_visible(self.FILTRO_ORDEN)

    # ------------------------------------------------------------------
    # Acciones
    # ------------------------------------------------------------------
    def _boton_de_producto(self, nombre):
        """Localizador del botón Add/Remove de un producto según su nombre."""
        return (
            By.XPATH,
            f"//div[@class='inventory_item'][.//div[contains(@class,'inventory_item_name') "
            f"and normalize-space()='{nombre}']]//button",
        )

    def agregar_al_carrito(self, nombre):
        """Agrega un producto por nombre y espera a que el botón cambie a 'Remove'."""
        localizador = self._boton_de_producto(nombre)
        self.click(localizador, f"'Add to cart' de {nombre}")
        self.espera.until(lambda d: d.find_element(*localizador).text == "Remove")
        logger.info("Producto agregado al carrito: %s", nombre)

    def quitar_del_carrito(self, nombre):
        localizador = self._boton_de_producto(nombre)
        self.click(localizador, f"'Remove' de {nombre}")
        self.espera.until(lambda d: d.find_element(*localizador).text == "Add to cart")
        logger.info("Producto quitado del carrito: %s", nombre)

    def agregar_primer_producto(self):
        """Agrega el primer producto del catálogo y devuelve sus datos."""
        datos = self.obtener_datos_producto(0)
        self.agregar_al_carrito(datos["nombre"])
        return datos

    def ordenar_por(self, valor):
        """Elige una opción del filtro de orden (az, za, lohi, hilo)."""
        Select(self.buscar(self.FILTRO_ORDEN)).select_by_value(valor)
        logger.info("Productos ordenados por '%s'", valor)
