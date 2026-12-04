"""
Fábrica de navegadores (WebDriver).

Crea Chrome, Firefox o Edge con la configuración que necesitan las pruebas.
Selenium Manager (Selenium 4.6+) descarga el driver correcto automáticamente,
así que no hace falta instalar chromedriver/geckodriver a mano.
"""

import logging
import os

from selenium import webdriver

logger = logging.getLogger(__name__)

NAVEGADORES_SOPORTADOS = ("chrome", "firefox", "edge")


def _opciones_chromium(opciones, headless):
    """Opciones comunes para Chrome y Edge (ambos basados en Chromium)."""
    opciones.add_argument("--window-size=1920,1080")
    opciones.add_argument("--incognito")
    # Evita el aviso de "contraseña filtrada" de Chrome, que tapa la página
    # después del login en saucedemo y rompe los clics siguientes.
    opciones.add_argument("--disable-features=PasswordLeakDetection")
    opciones.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    if headless:
        opciones.add_argument("--headless=new")
    # En servidores de CI (GitHub Actions define CI=true) Chrome necesita esto
    if os.getenv("CI"):
        opciones.add_argument("--no-sandbox")
        opciones.add_argument("--disable-dev-shm-usage")
    return opciones


def crear_driver(navegador="chrome", headless=False):
    """Devuelve un WebDriver listo para usar.

    Args:
        navegador: "chrome", "firefox" o "edge".
        headless: True para ejecutar sin abrir la ventana del navegador.
    """
    navegador = navegador.lower()
    if navegador not in NAVEGADORES_SOPORTADOS:
        raise ValueError(
            f"Navegador '{navegador}' no soportado. Opciones: {NAVEGADORES_SOPORTADOS}"
        )

    if navegador == "chrome":
        opciones = _opciones_chromium(webdriver.ChromeOptions(), headless)
        # Opcional: usar un Chrome/chromedriver específicos (casos avanzados)
        if os.getenv("CHROME_BINARY"):
            opciones.binary_location = os.environ["CHROME_BINARY"]
        servicio = webdriver.ChromeService(executable_path=os.getenv("CHROMEDRIVER_PATH"))
        driver = webdriver.Chrome(options=opciones, service=servicio)

    elif navegador == "edge":
        opciones = _opciones_chromium(webdriver.EdgeOptions(), headless)
        driver = webdriver.Edge(options=opciones)

    else:  # firefox
        opciones = webdriver.FirefoxOptions()
        if headless:
            opciones.add_argument("-headless")
        driver = webdriver.Firefox(options=opciones)
        driver.set_window_size(1920, 1080)

    logger.info("Navegador iniciado: %s (headless=%s)", navegador, headless)
    return driver
