"""
Encabezado común a las páginas internas de saucedemo
(inventario, carrito y checkout): logo, carrito y menú lateral.

Se usa por composición: cada página tiene un atributo `self.encabezado`.
"""

import logging

from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class HeaderComponent(BasePage):
    LOGO = (By.CLASS_NAME, "app_logo")
    TITULO_SECCION = (By.CLASS_NAME, "title")
    LINK_CARRITO = (By.CLASS_NAME, "shopping_cart_link")
    CONTADOR_CARRITO = (By.CLASS_NAME, "shopping_cart_badge")
    BOTON_MENU = (By.ID, "react-burger-menu-btn")
    LINK_LOGOUT = (By.ID, "logout_sidebar_link")

    def obtener_logo(self):
        return self.obtener_texto(self.LOGO)

    def obtener_titulo_seccion(self):
        return self.obtener_texto(self.TITULO_SECCION)

    def cantidad_en_carrito(self):
        """Número que muestra el ícono del carrito (0 si no se muestra)."""
        if not self.existe(self.CONTADOR_CARRITO):
            return 0
        return int(self.obtener_texto(self.CONTADOR_CARRITO))

    def esperar_cantidad_en_carrito(self, cantidad):
        """Espera hasta que el contador del carrito muestre `cantidad`."""
        self.espera.until(lambda _: self.cantidad_en_carrito() == cantidad)

    def abrir_carrito(self):
        self.click(self.LINK_CARRITO)
        self.esperar_url("cart.html")

    def menu_visible(self):
        return self.esta_visible(self.BOTON_MENU)

    def carrito_visible(self):
        return self.esta_visible(self.LINK_CARRITO)

    def cerrar_sesion(self):
        """Abre el menú lateral y hace clic en Logout."""
        self.click(self.BOTON_MENU)
        self.click(self.LINK_LOGOUT)
        logger.info("Sesión cerrada")
