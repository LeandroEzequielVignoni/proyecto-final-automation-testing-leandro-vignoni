# Testing QA – Entrega de Proyecto Final (Automatización)

| | |
|---|---|
| **Alumno** | Leandro Vignoni |
| **Plataforma UI** | Swag Labs – https://www.saucedemo.com |
| **API** | JSONPlaceholder – https://jsonplaceholder.typicode.com |
| **Repositorio** | https://github.com/LeandroEzequielVignoni/proyecto-final-automation-testing-leandro-vignoni |
| **Fecha de entrega** | _completar_ |

## Índice

1. Storytelling
2. Requerimientos ágiles
3. Plan de pruebas
4. Casos de prueba
5. Ejecución de pruebas
6. Gestión de defectos
7. Métricas y cobertura

---

## 1. Storytelling

> "Lucía quiere comprar una mochila y una luz para su bicicleta en Swag Labs. Ingresa con su usuario, recorre el catálogo, lo ordena por precio y agrega los productos al carrito. Revisa el carrito, completa su nombre y código postal, controla que el total con impuestos sea correcto y confirma la compra. Al instante ve el mensaje **'Thank you for your order!'** y su carrito queda vacío."

Flujo principal automatizado: **login → catálogo → carrito → checkout → confirmación**. Es el que cubre la prueba `test_compra_completa`.

---

## 2. Requerimientos ágiles

| Épica | Feature | User Story | Aceptación funcional | Aceptación no funcional | Manejo de errores |
|---|---|---|---|---|---|
| Acceso | Login | Como cliente, quiero iniciar sesión para acceder a la tienda | Con credenciales válidas se redirige a `/inventory.html` y se ve "Products" / "Swag Labs" | Login en menos de 10 s, incluso con el usuario con demora | Usuario bloqueado, credenciales incorrectas y campos vacíos muestran el mensaje correspondiente |
| Acceso | Logout y seguridad | Como cliente, quiero cerrar sesión para proteger mi cuenta | El menú lateral permite salir y vuelve al login | – | Entrar a páginas internas sin sesión redirige al login con un error |
| Catálogo | Listado de productos | Como cliente, quiero ver los productos con nombre, precio e imagen | Se listan los productos con nombre, precio e imagen propia | Interfaz con menú, filtro y carrito visibles | – |
| Catálogo | Ordenamiento | Como cliente, quiero ordenar productos por nombre o precio | El filtro ordena A-Z, Z-A, precio ascendente y descendente | – | – |
| Compra | Carrito | Como cliente, quiero agregar y quitar productos del carrito | El contador se actualiza y el carrito muestra los productos con el precio correcto | – | – |
| Compra | Checkout | Como cliente, quiero completar mis datos y confirmar la compra | Resumen con subtotal, impuesto y total correctos; mensaje de confirmación | – | Sin nombre, apellido o código postal no se puede avanzar |
| API | Posts | Como integrador, quiero consultar, crear, modificar y eliminar posts | GET 200, POST 201, PUT 200, DELETE 200 con estructura JSON válida | Respuesta en menos de 15 s (timeout) | Un id inexistente responde 404 |
| API | Usuarios y relaciones | Como integrador, quiero navegar usuario → posts → comentarios | Cada recurso referencia correctamente al anterior | – | Un usuario inexistente responde 404 |

---

## 3. Plan de pruebas

### Alcance

- **UI (SauceDemo):** login, logout, protección de páginas, catálogo, ordenamiento, carrito y checkout completo.
- **API (JSONPlaceholder):** recursos `/posts`, `/users` y `/comments` con los métodos GET, POST, PUT y DELETE.
- **Fuera de alcance:** pruebas de rendimiento con carga, accesibilidad, pruebas visuales y dispositivos móviles.

### Objetivos

1. Verificar automáticamente los criterios de aceptación de cada User Story.
2. Incluir escenarios positivos y negativos.
3. Detectar y documentar defectos con evidencia (capturas automáticas).
4. Contar con una suite de regresión que se ejecute sola en cada cambio (CI).

### Estrategia

| Tipo | Cómo se aplica |
|---|---|
| Funcional automatizada (UI) | Selenium WebDriver con Page Object Model y esperas explícitas |
| Funcional automatizada (API) | Requests: validación de códigos de estado, estructura y contenido JSON |
| Negativa | Credenciales inválidas, campos vacíos, recursos inexistentes (404) |
| Basada en datos | Parametrización con archivos CSV y JSON |
| Regresión | Ejecución completa en cada push con GitHub Actions |

### Recursos y entorno

| Recurso | Descripción |
|---|---|
| Tester | 1 (diseño y automatización) |
| Navegadores | Chrome (principal); Firefox y Edge soportados |
| Herramientas | Python, Pytest, Selenium, Requests, pytest-html, Git/GitHub, GitHub Actions |
| Datos de prueba | 6 usuarios de SauceDemo, 3 productos, 1 comprador válido, 3 combinaciones inválidas, 2 posts nuevos |

### Cronograma

| Etapa | Actividad |
|---|---|
| 1 | Estructura del framework, configuración y datos de prueba |
| 2 | Page Objects de SauceDemo |
| 3 | Pruebas de UI (login, catálogo, carrito, checkout) |
| 4 | Pruebas de API y encadenamiento |
| 5 | Reportes, capturas, logging e integración continua |
| 6 | Ejecución final, documentación y entrega |

---

## 4. Casos de prueba

| ID | User Story | Tipo | Pasos | Datos | Resultado esperado | Prueba automatizada |
|---|---|---|---|---|---|---|
| TC-UI-01 | Login | Positivo | 1. Abrir el login 2. Ingresar las credenciales 3. Clic en Login | `standard_user` / `secret_sauce` | Redirige a `/inventory.html`, se ve "Products" y "Swag Labs" | `test_login[usuario_estandar]` |
| TC-UI-02 | Login | Positivo (rendimiento) | Igual que TC-UI-01 | `performance_glitch_user` | Ingresa a pesar de la demora | `test_login[usuario_con_demora]` |
| TC-UI-03 | Login | Negativo | Igual que TC-UI-01 | `locked_out_user` | "Sorry, this user has been locked out." | `test_login[usuario_bloqueado]` |
| TC-UI-04 | Login | Negativo | Igual que TC-UI-01 | Contraseña incorrecta | "Username and password do not match…" | `test_login[password_incorrecta]` |
| TC-UI-05 | Login | Negativo | Login con usuario vacío | Usuario vacío | "Username is required" | `test_login[usuario_vacio]` |
| TC-UI-06 | Login | Negativo | Login con contraseña vacía | Contraseña vacía | "Password is required" | `test_login[password_vacia]` |
| TC-UI-07 | Logout | Positivo | 1. Iniciar sesión 2. Abrir el menú 3. Logout | Usuario estándar | Vuelve al formulario de login | `test_logout` |
| TC-UI-08 | Seguridad | Negativo | Abrir `/inventory.html` sin iniciar sesión | – | Login con el error "You can only access…" | `test_inventario_protegido_sin_sesion` |
| TC-UI-09 | Catálogo | Positivo | 1. Iniciar sesión 2. Verificar el título, los productos, el menú, el filtro y el carrito | – | Todo visible; el primer producto tiene nombre y precio | `test_catalogo_y_elementos_de_la_interfaz` |
| TC-UI-10 | Ordenamiento | Positivo | Elegir cada opción del filtro | az, za, lohi, hilo | Lista ordenada según la opción | `test_ordenar_productos[...]` |
| TC-UI-11 | Catálogo | Positivo (detecta bug) | Iniciar sesión con problem_user y comparar las imágenes | `problem_user` | Cada producto con su propia imagen | `test_imagenes_distintas_por_producto_problem_user` |
| TC-UI-12 | Carrito | Positivo | Agregar el primer producto y abrir el carrito | – | Contador de 0 a 1; producto y precio en el carrito | `test_agregar_primer_producto_al_carrito` |
| TC-UI-13 | Carrito | Positivo | Agregar 3 productos | `checkout.json` | Contador 3; los 3 en el carrito | `test_agregar_varios_productos` |
| TC-UI-14 | Carrito | Positivo | Agregar 2 productos y quitar 1 en el carrito | `checkout.json` | Queda 1 producto; contador 1 | `test_quitar_producto_del_carrito` |
| TC-UI-15 | Checkout | E2E | Agregar productos → carrito → datos → resumen → Finish | Comprador válido | Totales correctos; "Thank you for your order!"; carrito vacío | `test_compra_completa` |
| TC-UI-16 | Checkout | Negativo | Continuar con un dato faltante | Sin nombre / apellido / código postal | Mensaje "… is required"; no avanza | `test_checkout_con_datos_incompletos[...]` |
| TC-API-01 | Posts | Positivo | GET `/posts/1` | – | 200; estructura válida; id = 1 | `test_obtener_post_por_id` |
| TC-API-02 | Posts | Positivo | GET `/posts` | – | 200; 100 posts válidos con ids únicos | `test_listar_todos_los_posts` |
| TC-API-03 | Posts | Positivo | GET `/posts?userId=1` | userId = 1 | Solo posts del usuario 1 | `test_filtrar_posts_por_usuario` |
| TC-API-04 | Posts | Negativo | GET `/posts/99999` | id inexistente | 404 con cuerpo vacío | `test_obtener_post_inexistente` |
| TC-API-05 | Posts | Positivo | POST `/posts` | `api_posts.json` | 201; datos enviados más un id nuevo | `test_crear_post[...]` |
| TC-API-06 | Posts | Positivo | PUT `/posts/1` | `api_posts.json` | 200; datos actualizados | `test_actualizar_post` |
| TC-API-07 | Posts | Positivo | DELETE `/posts/1` | – | 200 con cuerpo vacío | `test_eliminar_post` |
| TC-API-08 | Usuarios | Positivo | GET `/users/1` | – | 200; estructura anidada válida | `test_obtener_usuario_con_datos_anidados` |
| TC-API-09 | Usuarios | Negativo | GET `/users/0` | id inexistente | 404 | `test_obtener_usuario_inexistente` |
| TC-API-10 | Relaciones | Encadenado | GET users → GET posts del usuario → GET comentarios del post | – | Cada respuesta referencia a la anterior | `test_flujo_usuario_posts_comentarios` |
| TC-API-11 | Relaciones | Encadenado | GET `/users/3` → POST `/posts` con su id | – | 201; post asociado al usuario | `test_crear_post_para_usuario_existente` |

---

## 5. Ejecución de pruebas

Las pruebas se ejecutan con `pytest` (local) o automáticamente en GitHub Actions. La evidencia de cada ejecución queda en:

- `reports/reporte.html`: estado, duración y detalle de cada prueba, con capturas de las fallas.
- `reports/ejecucion.log`: los pasos de cada prueba.
- `reports/screenshots/`: capturas automáticas con el nombre del test y la fecha y hora.
- Pestaña **Actions** de GitHub: historial de ejecuciones y reportes descargables.

### Resultado de la ejecución final

> Completar con los números del Summary de `reports/reporte.html` después de la ejecución final.

| Fecha | Total | ✅ Passed | ❌ Failed | 🟠 XFailed (bug conocido) | Duración | Navegador |
|---|---|---|---|---|---|---|
| _completar_ | 33 | _completar_ | _completar_ | _completar_ | _completar_ | Chrome |

---

## 6. Gestión de defectos

### 6.1 Proceso

1. **Detección:** una prueba automatizada falla, o se observa un comportamiento incorrecto. El framework guarda la captura de pantalla y el log.
2. **Registro:** se documenta el defecto con su resumen, los pasos, el resultado esperado y el obtenido, la severidad, la prioridad y la evidencia. Puede hacerse en esta tabla, en GitHub Issues o en Jira.
3. **Seguimiento en la suite:** mientras el defecto siga abierto, la prueba se marca con `@pytest.mark.xfail(reason="BUG-XXX")`. Así figura como *falla esperada* y no oculta fallas nuevas.
4. **Verificación:** cuando se corrige, la prueba pasa a XPASS. En ese momento se quita el `xfail` y se cierra el defecto.

### 6.2 Bug reports

| Bug ID | User Story | Resumen | Pasos para reproducir | Resultado esperado | Resultado obtenido | Severidad | Prioridad | Estado | Test vinculado | Evidencia |
|---|---|---|---|---|---|---|---|---|---|---|
| BUG-001 | Listado de productos | Con `problem_user` todos los productos muestran la misma imagen | 1. Login con `problem_user` / `secret_sauce` 2. Observar las imágenes del catálogo | Cada producto muestra su propia imagen | Todos los productos muestran la misma imagen | Media | Media | Open | TC-UI-11 | `reports/screenshots/test_imagenes_distintas_por_producto_problem_user_BUG_CONOCIDO_<fecha>.png` |

> SauceDemo incluye usuarios con defectos intencionales (`problem_user`, `error_user`) para practicar la detección de bugs.

---

## 7. Métricas y cobertura

| Métrica | Fórmula | Valor | Objetivo |
|---|---|---|---|
| Cobertura de funcionalidades críticas de UI | Funcionalidades con prueba / funcionalidades críticas (login, logout, catálogo, carrito, checkout) | 5/5 = **100 %** | ≥ 80 % |
| Cobertura de métodos HTTP | Métodos probados / métodos requeridos (GET, POST, PUT, DELETE) | 4/4 = **100 %** | 100 % |
| Proporción de casos negativos | Casos negativos / total de casos | 10/33 = **30 %** | ≥ 20 % |
| Casos basados en datos externos | Casos que leen sus datos de CSV/JSON / total | 14/33 = **42 %** | – |
| % de pruebas exitosas | Passed / (total − XFailed) | _completar tras la ejecución_ | ≥ 95 % |
| Defectos detectados | Cantidad de bugs registrados | 1 | – |

### Interpretación y mejoras propuestas

- **Cobertura:** los flujos críticos de UI y los métodos HTTP requeridos están cubiertos al 100 %.
- **Defectos:** BUG-001 queda documentado y vinculado a una prueba `xfail`, que avisará cuando se corrija.
- **Mejoras:**
  - Agregar pruebas para `error_user` (fallas en el checkout).
  - Agregar validaciones visuales para `visual_user`.
  - Ejecutar en varios navegadores en paralelo dentro del CI.
  - Medir tiempos de respuesta de la API con umbrales más exigentes.
