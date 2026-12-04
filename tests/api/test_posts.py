"""
Pruebas de API sobre el recurso /posts de JSONPlaceholder.

Cubren los métodos GET, POST, PUT y DELETE, con escenarios de éxito y de
error. Nota: JSONPlaceholder simula las escrituras (POST/PUT/DELETE
responden como si funcionaran, pero no guardan cambios en el servidor).
"""

import pytest

from utils.datos import como_parametros, leer_json
from utils.validaciones import ESQUEMA_POST, validar_estructura

pytestmark = pytest.mark.api

DATOS = leer_json("api_posts.json")
NUEVOS_POSTS = como_parametros(DATOS["nuevos_posts"], campo_id="caso")


@pytest.mark.smoke
def test_obtener_post_por_id(api):
    """GET /posts/1 devuelve 200 y un post con la estructura esperada."""
    respuesta = api.get("/posts/1")

    assert respuesta.status_code == 200
    assert "application/json" in respuesta.headers["Content-Type"]

    post = respuesta.json()
    validar_estructura(post, ESQUEMA_POST)
    assert post["id"] == 1
    assert post["title"].strip(), "El título no debería estar vacío"


def test_listar_todos_los_posts(api):
    """GET /posts devuelve la lista completa (100 posts) con estructura válida."""
    respuesta = api.get("/posts")

    assert respuesta.status_code == 200
    posts = respuesta.json()
    assert isinstance(posts, list)
    assert len(posts) == 100, f"Se esperaban 100 posts y llegaron {len(posts)}"
    for post in posts:
        validar_estructura(post, ESQUEMA_POST, ruta=f"post[{post.get('id')}]")

    ids = [post["id"] for post in posts]
    assert len(ids) == len(set(ids)), "Hay posts con id repetido"


def test_filtrar_posts_por_usuario(api):
    """GET /posts?userId=1 devuelve solamente posts de ese usuario."""
    respuesta = api.get("/posts", params={"userId": 1})

    assert respuesta.status_code == 200
    posts = respuesta.json()
    assert len(posts) > 0, "El usuario 1 debería tener posts"
    assert all(post["userId"] == 1 for post in posts), "El filtro devolvió posts de otro usuario"


@pytest.mark.negativo
def test_obtener_post_inexistente(api):
    """Escenario de error: GET a un id que no existe responde 404 con cuerpo vacío."""
    respuesta = api.get(f"/posts/{DATOS['id_inexistente']}")

    assert respuesta.status_code == 404
    assert respuesta.json() == {}


@pytest.mark.parametrize("nuevo_post", NUEVOS_POSTS)
def test_crear_post(api, nuevo_post):
    """POST /posts responde 201 y devuelve el post creado con un id asignado."""
    cuerpo = {clave: valor for clave, valor in nuevo_post.items() if clave != "caso"}

    respuesta = api.post("/posts", cuerpo)

    assert respuesta.status_code == 201
    creado = respuesta.json()
    validar_estructura(creado, ESQUEMA_POST)
    assert creado["title"] == cuerpo["title"]
    assert creado["body"] == cuerpo["body"]
    assert creado["userId"] == cuerpo["userId"]
    assert creado["id"] > 100, "El post nuevo debería recibir un id posterior a los existentes"


def test_actualizar_post(api):
    """PUT /posts/1 reemplaza el post y devuelve los datos actualizados."""
    cambios = DATOS["post_actualizado"]

    respuesta = api.put(f"/posts/{cambios['id']}", cambios)

    assert respuesta.status_code == 200
    actualizado = respuesta.json()
    validar_estructura(actualizado, ESQUEMA_POST)
    assert actualizado == cambios


def test_eliminar_post(api):
    """DELETE /posts/1 responde 200 con un cuerpo vacío."""
    respuesta = api.delete("/posts/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == {}
