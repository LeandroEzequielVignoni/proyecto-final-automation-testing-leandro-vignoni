"""Página de login de saucedemo (https://www.saucedemo.com/)."""

import logging

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from pages.inventory_page import InventoryPage

logger = logging.getLogger(__name__)


class LoginPage(BasePage):
    RUTA = ""

    CAMPO_USUARIO = (By.ID, "user-name")
    CAMPO_PASSWORD = (By.ID, "password")
    BOTON_LOGIN = (By.ID, "login-button")
    MENSAJE_ERROR = (By.CSS_SELECTOR, "[data-test='error']")
    LOGO_LOGIN = (By.CLASS_NAME, "login_logo")

    def abrir(self):
        super().abrir()
        self.buscar(self.CAMPO_USUARIO)
        return self

    def esta_cargada(self):
        """True si el formulario de login está en pantalla."""
        return self.esta_visible(self.BOTON_LOGIN)

    def iniciar_sesion(self, usuario, password):
        """Completa el formulario y hace clic en Login."""
        logger.info("Iniciando sesión con el usuario '%s'", usuario)
        self.escribir(self.CAMPO_USUARIO, usuario)
        self.escribir(self.CAMPO_PASSWORD, password)
        self.click(self.BOTON_LOGIN)

    def iniciar_sesion_exitosa(self, usuario, password):
        """Login que debe funcionar: espera el inventario y lo devuelve."""
        self.iniciar_sesion(usuario, password)
        inventario = InventoryPage(self.driver)
        inventario.esperar_carga()
        return inventario

    def obtener_mensaje_error(self):
        mensaje = self.obtener_texto(self.MENSAJE_ERROR)
        logger.info("Mensaje de error mostrado: %s", mensaje)
        return mensaje
