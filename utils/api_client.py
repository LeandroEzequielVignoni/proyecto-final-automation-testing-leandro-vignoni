"""
Cliente HTTP reutilizable para las pruebas de API.

Envuelve la biblioteca Requests para:
- No repetir la URL base en cada test
- Aplicar siempre un timeout
- Registrar en el log cada petición y su respuesta (útil para depurar)
"""

import json
import logging

import requests

from utils.config import API_BASE_URL, TIEMPO_API

logger = logging.getLogger(__name__)


class ApiClient:
    """Cliente simple para una API REST."""

    def __init__(self, base_url=API_BASE_URL, timeout=TIEMPO_API):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.sesion = requests.Session()
        self.sesion.headers.update({
            "Content-Type": "application/json; charset=UTF-8",
            "Accept": "application/json",
            "User-Agent": "proyecto-final-automation-testing/1.0",
        })

    def _enviar(self, metodo, endpoint, **kwargs):
        """Envía la petición y registra el detalle en el log."""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        logger.info("API -> %s %s", metodo, url)
        if kwargs.get("params"):
            logger.info("API    parámetros: %s", kwargs["params"])
        if "json" in kwargs:
            logger.info("API    cuerpo: %s", json.dumps(kwargs["json"], ensure_ascii=False))

        respuesta = self.sesion.request(metodo, url, timeout=self.timeout, **kwargs)

        logger.info(
            "API <- %s %s (%.0f ms)",
            respuesta.status_code,
            respuesta.reason,
            respuesta.elapsed.total_seconds() * 1000,
        )
        logger.debug("API    respuesta: %s", respuesta.text[:500])
        return respuesta

    def get(self, endpoint, params=None):
        return self._enviar("GET", endpoint, params=params)

    def post(self, endpoint, cuerpo):
        return self._enviar("POST", endpoint, json=cuerpo)

    def put(self, endpoint, cuerpo):
        return self._enviar("PUT", endpoint, json=cuerpo)

    def patch(self, endpoint, cuerpo):
        return self._enviar("PATCH", endpoint, json=cuerpo)

    def delete(self, endpoint):
        return self._enviar("DELETE", endpoint)

    def cerrar(self):
        self.sesion.close()
