"""Página del carrito de compras (/cart.html)."""

import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage
from pages.header_component import HeaderComponent

logger = logging.getLogger(__name__)


class CartPage(BasePage):
    RUTA = "cart.html"

    TITULO_SECCION = (By.CLASS_NAME, "title")
    LISTA_CARRITO = (By.CLASS_NAME, "cart_list")
    ITEM = (By.CLASS_NAME, "cart_item")
    NOMBRE_ITEM = (By.CLASS_NAME, "inventory_item_name")
    PRECIO_ITEM = (By.CLASS_NAME, "inventory_item_price")
    BOTON_CHECKOUT = (By.ID, "checkout")
    BOTON_SEGUIR_COMPRANDO = (By.ID, "continue-shopping")

    def __init__(self, driver):
        super().__init__(driver)
        self.encabezado = HeaderComponent(driver)

    def esperar_carga(self):
        """Espera a que la página del carrito termine de mostrarse.

        Cambiar la URL a /cart.html no alcanza: la página todavía puede estar
        dibujando los productos. Por eso se espera el título "Your Cart" y
        la lista del carrito antes de leer su contenido.
        """
        self.esperar_url(self.RUTA)
        self.espera.until(EC.text_to_be_present_in_element(self.TITULO_SECCION, "Your Cart"))
        self.espera.until(EC.presence_of_element_located(self.LISTA_CARRITO))
        return self

    def obtener_items(self):
        """Devuelve [{'nombre': ..., 'precio': ...}] de cada producto del carrito.

        Primero espera a que el carrito cargue; si está vacío devuelve [].
        """
        self.esperar_carga()
        items = []
        for item in self.driver.find_elements(*self.ITEM):
            items.append({
                "nombre": item.find_element(*self.NOMBRE_ITEM).text,
                "precio": float(item.find_element(*self.PRECIO_ITEM).text.replace("$", "")),
            })
        logger.info("Productos en el carrito: %s", [i["nombre"] for i in items])
        return items

    def obtener_nombres(self):
        return [item["nombre"] for item in self.obtener_items()]

    def quitar_producto(self, nombre):
        """Hace clic en 'Remove' del producto indicado y espera que desaparezca."""
        boton = (
            By.XPATH,
            f"//div[@class='cart_item'][.//div[contains(@class,'inventory_item_name') "
            f"and normalize-space()='{nombre}']]//button",
        )
        self.click(boton, f"'Remove' de {nombre} en el carrito")
        self.espera.until(lambda _: nombre not in self.obtener_nombres())
        logger.info("Producto eliminado del carrito: %s", nombre)

    def ir_al_checkout(self):
        self.click(self.BOTON_CHECKOUT)
        self.esperar_url("checkout-step-one.html")