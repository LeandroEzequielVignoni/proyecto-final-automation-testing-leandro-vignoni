"""
Clase base del patrón Page Object Model.

Todas las páginas heredan de BasePage, que contiene las acciones genéricas
(buscar, hacer clic, escribir, esperar). Así cada página solo define sus
localizadores y sus acciones de negocio, y los tests nunca usan Selenium
directamente.
"""

import logging

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.config import BASE_URL, TIEMPO_ESPERA

logger = logging.getLogger(__name__)


class BasePage:
    """Acciones comunes a todas las páginas."""

    # Cada página define la ruta que se agrega a BASE_URL (ej: "inventory.html")
    RUTA = ""

    def __init__(self, driver, tiempo_espera=TIEMPO_ESPERA):
        self.driver = driver
        self.espera = WebDriverWait(driver, tiempo_espera)

    # ------------------------------------------------------------------
    # Navegación
    # ------------------------------------------------------------------
    def abrir(self):
        """Navega directamente a la URL de la página."""
        url = f"{BASE_URL}/{self.RUTA}"
        logger.info("Abriendo %s", url)
        self.driver.get(url)
        return self

    @property
    def url_actual(self):
        return self.driver.current_url

    @property
    def titulo_pestania(self):
        return self.driver.title

    def esperar_url(self, fragmento):
        """Espera a que la URL contenga el fragmento indicado."""
        self.espera.until(EC.url_contains(fragmento))

    # ------------------------------------------------------------------
    # Búsqueda de elementos (siempre con espera explícita)
    # ------------------------------------------------------------------
    def buscar(self, localizador):
        """Espera a que el elemento sea visible y lo devuelve."""
        return self.espera.until(EC.visibility_of_element_located(localizador))

    def buscar_todos(self, localizador):
        """Espera a que haya al menos un elemento visible y devuelve todos."""
        return self.espera.until(EC.visibility_of_all_elements_located(localizador))

    def existe(self, localizador):
        """True si el elemento está en la página (sin esperar)."""
        return len(self.driver.find_elements(*localizador)) > 0

    def esta_visible(self, localizador, tiempo=3):
        """True si el elemento se vuelve visible dentro de `tiempo` segundos."""
        try:
            WebDriverWait(self.driver, tiempo).until(
                EC.visibility_of_element_located(localizador)
            )
            return True
        except TimeoutException:
            return False

    # ------------------------------------------------------------------
    # Interacciones
    # ------------------------------------------------------------------
    def click(self, localizador, descripcion=None):
        """Espera a que el elemento sea clickeable y hace clic."""
        logger.info("Click en %s", descripcion or localizador[1])
        self.espera.until(EC.element_to_be_clickable(localizador)).click()

    def escribir(self, localizador, texto):
        """Limpia el campo y escribe el texto indicado."""
        campo = self.buscar(localizador)
        campo.clear()
        if texto:
            campo.send_keys(texto)
        logger.info("Escribiendo '%s' en %s", texto, localizador[1])

    def obtener_texto(self, localizador):
        return self.buscar(localizador).text
