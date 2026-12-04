"""
Pruebas de API sobre /users y encadenamiento de peticiones.

En el encadenamiento, cada petición usa datos obtenidos en la anterior.
"""

import logging

import pytest

from utils.validaciones import (
    ESQUEMA_COMENTARIO,
    ESQUEMA_POST,
    ESQUEMA_USUARIO,
    validar_estructura,
)

pytestmark = pytest.mark.api
logger = logging.getLogger(__name__)


def test_obtener_usuario_con_datos_anidados(api):
    """GET /users/1 devuelve un usuario con dirección, empresa y email válidos."""
    respuesta = api.get("/users/1")

    assert respuesta.status_code == 200
    usuario = respuesta.json()
    validar_estructura(usuario, ESQUEMA_USUARIO)
    assert usuario["id"] == 1
    assert "@" in usuario["email"], f"Email inválido: {usuario['email']}"


@pytest.mark.negativo
def test_obtener_usuario_inexistente(api):
    """Escenario de error: GET /users/0 responde 404."""
    respuesta = api.get("/users/0")

    assert respuesta.status_code == 404
    assert respuesta.json() == {}


@pytest.mark.encadenado
def test_flujo_usuario_posts_comentarios(api):
    """Encadenado: usuario -> sus posts -> comentarios del primer post."""
    # 1) Obtener la lista de usuarios y elegir el primero
    respuesta_usuarios = api.get("/users")
    assert respuesta_usuarios.status_code == 200
    usuario = respuesta_usuarios.json()[0]
    validar_estructura(usuario, ESQUEMA_USUARIO)
    logger.info("Usuario elegido: %s (id=%s)", usuario["name"], usuario["id"])

    # 2) Con el id del usuario, obtener sus posts
    respuesta_posts = api.get("/posts", params={"userId": usuario["id"]})
    assert respuesta_posts.status_code == 200
    posts = respuesta_posts.json()
    assert posts, "El usuario no tiene posts"
    assert all(post["userId"] == usuario["id"] for post in posts)
    primer_post = posts[0]
    validar_estructura(primer_post, ESQUEMA_POST)
    logger.info("Primer post del usuario: id=%s", primer_post["id"])

    # 3) Con el id del post, obtener sus comentarios
    respuesta_comentarios = api.get("/comments", params={"postId": primer_post["id"]})
    assert respuesta_comentarios.status_code == 200
    comentarios = respuesta_comentarios.json()
    assert comentarios, "El post no tiene comentarios"
    for comentario in comentarios:
        validar_estructura(comentario, ESQUEMA_COMENTARIO)
        assert comentario["postId"] == primer_post["id"]
    logger.info("Comentarios encontrados: %d", len(comentarios))


@pytest.mark.encadenado
def test_crear_post_para_usuario_existente(api):
    """Encadenado: obtiene un usuario y crea un post a su nombre con POST."""
    usuario = api.get("/users/3").json()

    nuevo_post = {
        "title": f"Post de {usuario['username']}",
        "body": "Creado a partir de los datos de otra petición.",
        "userId": usuario["id"],
    }
    respuesta = api.post("/posts", nuevo_post)

    assert respuesta.status_code == 201
    creado = respuesta.json()
    assert creado["userId"] == usuario["id"]
    assert creado["title"] == f"Post de {usuario['username']}"
