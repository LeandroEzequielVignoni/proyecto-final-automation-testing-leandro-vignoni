"""
Configuración global de Pytest (aplica a pruebas de UI y de API).

Acá se resuelve todo lo transversal del framework:
- Opciones de línea de comandos: --navegador y --headless
- Personalización del reporte HTML (título, datos del entorno, columna Descripción)
- Captura de pantalla automática cuando falla una prueba de UI,
  guardada en reports/screenshots/ y adjuntada al reporte
- Registro en el log del inicio, resultado y duración de cada prueba
"""

import base64
import logging
import re
from datetime import datetime

import pytest

from utils import config as cfg

logger = logging.getLogger("framework")


# ----------------------------------------------------------------------
# Opciones de línea de comandos
# ----------------------------------------------------------------------
def pytest_addoption(parser):
    parser.addoption(
        "--navegador",
        action="store",
        default=cfg.NAVEGADOR,
        choices=("chrome", "firefox", "edge"),
        help="Navegador para las pruebas de UI (por defecto: chrome)",
    )
    parser.addoption(
        "--headless",
        action="store_true",
        default=cfg.HEADLESS,
        help="Ejecutar el navegador sin ventana visible",
    )


def pytest_configure(config):
    # Asegura que existan las carpetas de reportes y capturas
    cfg.CARPETA_CAPTURAS.mkdir(parents=True, exist_ok=True)

    # El log guarda el detalle de NUESTRO código; las librerías solo avisos y errores
    for libreria in ("selenium", "urllib3", "requests"):
        logging.getLogger(libreria).setLevel(logging.WARNING)

    # Datos del entorno que se muestran en la sección "Environment" del reporte
    try:
        from pytest_metadata.plugin import metadata_key
        metadatos = config.stash[metadata_key]
        metadatos["Proyecto"] = "Proyecto Final - Automation Testing"
        metadatos["Sitio web (UI)"] = cfg.BASE_URL
        metadatos["API"] = cfg.API_BASE_URL
        metadatos["Navegador"] = config.getoption("--navegador")
        metadatos["Headless"] = str(config.getoption("--headless"))
    except (ImportError, KeyError):
        pass  # pytest-html no instalado: el reporte simplemente no se genera


# ----------------------------------------------------------------------
# Personalización del reporte HTML (pytest-html)
# ----------------------------------------------------------------------
def pytest_html_report_title(report):
    report.title = "Reporte de Pruebas Automatizadas - SauceDemo (UI) y JSONPlaceholder (API)"


def pytest_html_results_table_header(cells):
    cells.insert(2, "<th>Descripción</th>")


def pytest_html_results_table_row(report, cells):
    cells.insert(2, f"<td>{getattr(report, 'descripcion', '')}</td>")


# ----------------------------------------------------------------------
# Log de cada prueba
# ----------------------------------------------------------------------
@pytest.fixture(autouse=True)
def registrar_inicio_y_fin(request):
    logger.info("=" * 70)
    logger.info("INICIO DEL TEST: %s", request.node.nodeid)
    yield
    logger.info("FIN DEL TEST: %s", request.node.name)


# ----------------------------------------------------------------------
# Capturas de pantalla y resultado en el reporte
# ----------------------------------------------------------------------
def _nombre_archivo_seguro(texto):
    """Convierte 'test_login[usuario_bloqueado]' en 'test_login-usuario_bloqueado'."""
    return re.sub(r"[^\w\-]+", "-", texto).strip("-")


def _guardar_captura(item, driver, motivo):
    """Guarda la captura con nombre descriptivo y la devuelve en base64."""
    marca_tiempo = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    nombre = f"{_nombre_archivo_seguro(item.name)}_{motivo}_{marca_tiempo}.png"
    ruta = cfg.CARPETA_CAPTURAS / nombre
    png = driver.get_screenshot_as_png()
    ruta.write_bytes(png)
    logger.error("Captura de pantalla guardada: %s", ruta)
    return base64.b64encode(png).decode("utf-8")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    resultado = yield
    reporte = resultado.get_result()

    # Primera línea del docstring del test -> columna "Descripción" del reporte
    documentacion = getattr(item.function, "__doc__", None) or ""
    reporte.descripcion = documentacion.strip().split("\n")[0]

    driver = item.funcargs.get("driver") if hasattr(item, "funcargs") else None
    es_falla = reporte.failed and reporte.when in ("setup", "call")
    es_defecto_conocido = hasattr(reporte, "wasxfail") and reporte.when == "call"

    # Captura automática si falló una prueba de UI (o como evidencia de un bug conocido)
    if driver is not None and (es_falla or es_defecto_conocido):
        motivo = "FALLO" if es_falla else "BUG_CONOCIDO"
        try:
            imagen = _guardar_captura(item, driver, motivo)
            plugin_html = item.config.pluginmanager.getplugin("html")
            if plugin_html is not None:
                extras = getattr(reporte, "extras", [])
                extras.append(plugin_html.extras.url(driver.current_url, name="URL al momento del error"))
                extras.append(plugin_html.extras.png(imagen, name="Captura de pantalla"))
                reporte.extras = extras
        except Exception as error:  # el navegador pudo haberse cerrado
            logger.warning("No se pudo tomar la captura de pantalla: %s", error)

    # Resultado y duración de cada prueba en el log
    if reporte.when == "call" or (reporte.when == "setup" and not reporte.passed):
        if hasattr(reporte, "wasxfail"):
            estado = "FALLA ESPERADA (defecto conocido)"
        else:
            estado = reporte.outcome.upper()
        logger.info("RESULTADO: %s | %s | %.2f s", estado, item.name, reporte.duration)
        if reporte.failed and call.excinfo is not None:
            logger.error("Detalle del error: %s", call.excinfo.exconly()[:500])
