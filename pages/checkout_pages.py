"""
Páginas del proceso de compra (checkout):

1. CheckoutInfoPage      -> /checkout-step-one.html  (datos del comprador)
2. CheckoutOverviewPage  -> /checkout-step-two.html  (resumen y totales)
3. CheckoutCompletePage  -> /checkout-complete.html  (confirmación)
"""

import logging

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from pages.header_component import HeaderComponent

logger = logging.getLogger(__name__)


def _a_numero(texto):
    """Convierte 'Item total: $29.99' en 29.99."""
    return float(texto.split("$")[-1])


class CheckoutInfoPage(BasePage):
    RUTA = "checkout-step-one.html"

    CAMPO_NOMBRE = (By.ID, "first-name")
    CAMPO_APELLIDO = (By.ID, "last-name")
    CAMPO_CODIGO_POSTAL = (By.ID, "postal-code")
    BOTON_CONTINUAR = (By.ID, "continue")
    MENSAJE_ERROR = (By.CSS_SELECTOR, "[data-test='error']")

    def __init__(self, driver):
        super().__init__(driver)
        self.encabezado = HeaderComponent(driver)

    def completar_datos(self, nombre, apellido, codigo_postal):
        logger.info("Completando datos de envío: %s %s (%s)", nombre, apellido, codigo_postal)
        self.escribir(self.CAMPO_NOMBRE, nombre)
        self.escribir(self.CAMPO_APELLIDO, apellido)
        self.escribir(self.CAMPO_CODIGO_POSTAL, codigo_postal)

    def continuar(self):
        self.click(self.BOTON_CONTINUAR)

    def continuar_al_resumen(self):
        """Continuar cuando los datos son válidos: espera el paso 2."""
        self.continuar()
        self.esperar_url(CheckoutOverviewPage.RUTA)
        return CheckoutOverviewPage(self.driver)

    def obtener_mensaje_error(self):
        mensaje = self.obtener_texto(self.MENSAJE_ERROR)
        logger.info("Mensaje de error mostrado: %s", mensaje)
        return mensaje


class CheckoutOverviewPage(BasePage):
    RUTA = "checkout-step-two.html"

    ITEM = (By.CLASS_NAME, "cart_item")
    NOMBRE_ITEM = (By.CLASS_NAME, "inventory_item_name")
    SUBTOTAL = (By.CLASS_NAME, "summary_subtotal_label")
    IMPUESTO = (By.CLASS_NAME, "summary_tax_label")
    TOTAL = (By.CLASS_NAME, "summary_total_label")
    BOTON_FINALIZAR = (By.ID, "finish")

    def __init__(self, driver):
        super().__init__(driver)
        self.encabezado = HeaderComponent(driver)

    def obtener_nombres(self):
        return [elemento.text for elemento in self.buscar_todos(self.NOMBRE_ITEM)]

    def obtener_subtotal(self):
        return _a_numero(self.obtener_texto(self.SUBTOTAL))

    def obtener_impuesto(self):
        return _a_numero(self.obtener_texto(self.IMPUESTO))

    def obtener_total(self):
        return _a_numero(self.obtener_texto(self.TOTAL))

    def finalizar_compra(self):
        self.click(self.BOTON_FINALIZAR)
        self.esperar_url(CheckoutCompletePage.RUTA)
        logger.info("Compra finalizada")
        return CheckoutCompletePage(self.driver)


class CheckoutCompletePage(BasePage):
    RUTA = "checkout-complete.html"

    TITULO_CONFIRMACION = (By.CLASS_NAME, "complete-header")
    TEXTO_CONFIRMACION = (By.CLASS_NAME, "complete-text")
    BOTON_VOLVER = (By.ID, "back-to-products")

    def __init__(self, driver):
        super().__init__(driver)
        self.encabezado = HeaderComponent(driver)

    def obtener_titulo_confirmacion(self):
        return self.obtener_texto(self.TITULO_CONFIRMACION)

    def volver_a_productos(self):
        self.click(self.BOTON_VOLVER)
        self.esperar_url("inventory.html")
