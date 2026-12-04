"""
Validación de la estructura de respuestas JSON.

Un "esquema" es un diccionario {campo: tipo}. Si el tipo es otro
diccionario, se valida el objeto anidado. Ejemplo:

    ESQUEMA_POST = {"userId": int, "id": int, "title": str, "body": str}
"""


def validar_estructura(dato, esquema, ruta="respuesta"):
    """Verifica que `dato` tenga todos los campos del esquema con el tipo correcto.

    Lanza AssertionError indicando exactamente qué campo falló.
    """
    assert isinstance(dato, dict), f"{ruta}: se esperaba un objeto JSON y llegó {type(dato).__name__}"

    for campo, tipo in esquema.items():
        ruta_campo = f"{ruta}.{campo}"
        assert campo in dato, f"Falta el campo obligatorio '{ruta_campo}'"

        if isinstance(tipo, dict):
            validar_estructura(dato[campo], tipo, ruta_campo)
        else:
            assert isinstance(dato[campo], tipo), (
                f"'{ruta_campo}' debería ser {tipo.__name__} "
                f"y es {type(dato[campo]).__name__} ({dato[campo]!r})"
            )


# Esquemas de JSONPlaceholder
ESQUEMA_POST = {"userId": int, "id": int, "title": str, "body": str}

ESQUEMA_COMENTARIO = {"postId": int, "id": int, "name": str, "email": str, "body": str}

ESQUEMA_USUARIO = {
    "id": int,
    "name": str,
    "username": str,
    "email": str,
    "address": {
        "street": str,
        "city": str,
        "zipcode": str,
        "geo": {"lat": str, "lng": str},
    },
    "phone": str,
    "website": str,
    "company": {"name": str},
}
