"""
Lectura de datos de prueba desde archivos externos (CSV y JSON).

Separar los datos del código permite agregar nuevos casos de prueba
editando un archivo, sin modificar los tests.
"""

import csv
import json

import pytest

from utils.config import CARPETA_DATOS


def leer_json(nombre_archivo):
    """Lee un archivo JSON de la carpeta datos/ y devuelve su contenido."""
    with open(CARPETA_DATOS / nombre_archivo, encoding="utf-8") as archivo:
        return json.load(archivo)


def leer_csv(nombre_archivo):
    """Lee un CSV de la carpeta datos/ y devuelve una lista de diccionarios.

    Cada fila es un diccionario {columna: valor}.
    """
    with open(CARPETA_DATOS / nombre_archivo, encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def como_parametros(filas, campo_id):
    """Convierte una lista de diccionarios en parámetros de pytest.

    Usa el valor de `campo_id` como nombre de cada caso, para que en el
    reporte se vea, por ejemplo, test_login[usuario_bloqueado].
    """
    return [pytest.param(fila, id=fila[campo_id]) for fila in filas]


def obtener_usuario(tipo):
    """Devuelve (usuario, contraseña) del archivo datos/usuarios.json."""
    usuario = leer_json("usuarios.json")[tipo]
    return usuario["usuario"], usuario["password"]
