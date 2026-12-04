"""
Configuración central del framework.

Todos los valores se pueden cambiar con variables de entorno sin tocar el
código (útil para CI/CD o para apuntar a otro ambiente).
"""

import os
from pathlib import Path

# Rutas del proyecto
RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
CARPETA_DATOS = RAIZ_PROYECTO / "datos"
CARPETA_REPORTES = RAIZ_PROYECTO / "reports"
CARPETA_CAPTURAS = CARPETA_REPORTES / "screenshots"

# Sitios bajo prueba
BASE_URL = os.getenv("BASE_URL", "https://www.saucedemo.com").rstrip("/")
API_BASE_URL = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com").rstrip("/")

# Tiempos (segundos)
TIEMPO_ESPERA = int(os.getenv("TIEMPO_ESPERA", "10"))   # esperas explícitas de Selenium
TIEMPO_API = int(os.getenv("TIEMPO_API", "15"))         # timeout de cada petición HTTP

# Navegador por defecto (se puede pisar con --navegador y --headless)
NAVEGADOR = os.getenv("NAVEGADOR", "chrome").lower()
HEADLESS = os.getenv("HEADLESS", "0") == "1"
