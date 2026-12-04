# Proyecto Final – Framework de Automatización de Pruebas

![Pruebas automatizadas](https://github.com/LeandroEzequielVignoni/proyecto-final-automation-testing-leandro-vignoni/actions/workflows/pruebas.yml/badge.svg)

**Alumno:** Leandro Vignoni
**Sitio web bajo prueba (UI):** [saucedemo.com](https://www.saucedemo.com)
**API bajo prueba:** [JSONPlaceholder](https://jsonplaceholder.typicode.com)

---

## 🎯 Propósito del proyecto

Framework de testing automatizado en Python que combina:

- **Pruebas de UI** con Selenium WebDriver sobre la tienda demo SauceDemo, organizadas con el patrón **Page Object Model**.
- **Pruebas de API** con la biblioteca Requests sobre la API pública JSONPlaceholder.
- **Reportes visuales** (HTML con capturas de pantalla de las fallas) y **logs detallados** para interpretar los resultados y depurar.
- **Integración continua** con GitHub Actions: las pruebas corren solas en cada push.

En total son **33 pruebas** (21 de UI y 12 de API). Cubren flujos completos como login, catálogo, carrito y checkout, junto con escenarios negativos y peticiones encadenadas.

## 🛠️ Tecnologías utilizadas

| Tecnología | Uso |
|---|---|
| Python 3.10+ | Lenguaje principal |
| Pytest | Framework de testing (fixtures, parametrización, marcadores) |
| Selenium WebDriver | Automatización del navegador (Chrome, Firefox o Edge) |
| Requests | Pruebas de API REST |
| pytest-html | Reporte HTML de resultados |
| logging (Python) | Registro de los pasos de cada prueba |
| Git y GitHub | Control de versiones y repositorio |
| GitHub Actions | Ejecución automática de las pruebas (CI/CD) |

## 📁 Estructura del proyecto

```
proyecto-final-automation-testing-leandro-vignoni/
├── .github/workflows/
│   └── pruebas.yml            # CI: ejecuta las pruebas en cada push y guarda los reportes
├── datos/                     # Datos de prueba externos
│   ├── login_casos.csv        # Casos de login (positivos y negativos) para parametrizar
│   ├── usuarios.json          # Credenciales
│   ├── checkout.json          # Productos, comprador válido y datos inválidos
│   └── api_posts.json         # Cuerpos de las peticiones POST/PUT
├── docs/
│   └── Documentacion_QA.md    # Plan de pruebas, casos de prueba, defectos y métricas
├── pages/                     # Page Object Model: una clase por página
│   ├── base_page.py           # Acciones genéricas con esperas explícitas
│   ├── header_component.py    # Encabezado común (carrito, menú, logout)
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   └── checkout_pages.py      # Datos de envío, resumen y confirmación
├── reports/                   # Se genera al ejecutar: reporte HTML, log y capturas
│   └── screenshots/
├── tests/
│   ├── ui/                    # Pruebas de interfaz
│   │   ├── conftest.py        # Fixtures: navegador, login, sesión iniciada
│   │   ├── test_login.py
│   │   ├── test_inventario.py
│   │   ├── test_carrito.py
│   │   └── test_checkout.py
│   └── api/                   # Pruebas de API
│       ├── conftest.py        # Fixture: cliente HTTP
│       ├── test_posts.py
│       └── test_usuarios.py
├── utils/
│   ├── config.py              # URLs, tiempos de espera y rutas (configurables por variables de entorno)
│   ├── driver_factory.py      # Crea el navegador (Chrome/Firefox/Edge, normal o headless)
│   ├── api_client.py          # Cliente HTTP con timeout y log de cada petición
│   ├── datos.py               # Lectura de CSV/JSON y parametrización
│   └── validaciones.py        # Validación de estructura de respuestas JSON
├── conftest.py                # Hooks globales: capturas en fallos, reporte y logs
├── pytest.ini                 # Configuración de Pytest, marcadores y logging
├── requirements.txt
└── README.md
```

### ¿Cómo está organizado el código?

- **Page Object Model:** cada página de SauceDemo es una clase en `pages/`. Contiene sus localizadores y métodos que representan acciones del usuario, como `iniciar_sesion()`, `agregar_al_carrito()` o `finalizar_compra()`. Los tests solo llaman a esos métodos y nunca usan Selenium directamente. Así, si la página cambia, se corrige en un solo lugar.
- **Esperas explícitas:** `BasePage` espera a que cada elemento esté visible o se pueda clickear antes de usarlo. No se usan `time.sleep()`.
- **Pruebas independientes:** cada test de UI abre un navegador nuevo y lo cierra al terminar, aunque falle. La falla de un test no afecta a los demás.
- **Agregar una prueba nueva** es simple: se crea un método en la página correspondiente (si hace falta) y un test que lo use. Para sumar un caso de login, alcanza con agregar una fila a `datos/login_casos.csv`.

## 🧪 Casos de prueba

### UI – SauceDemo (21 pruebas)

| Archivo | Prueba | Qué valida |
|---|---|---|
| `test_login.py` | `test_login[...]` ×6 | Parametrizado con `login_casos.csv`. Login exitoso (usuario estándar y usuario con demora) y **4 escenarios negativos**: usuario bloqueado, contraseña incorrecta, usuario vacío y contraseña vacía. |
| | `test_logout` | Cerrar sesión desde el menú lateral vuelve al login. |
| | `test_inventario_protegido_sin_sesion` | Entrar a `/inventory.html` sin login redirige con un mensaje de error. |
| `test_inventario.py` | `test_catalogo_y_elementos_de_la_interfaz` | Título, productos visibles, menú, filtro, carrito, y nombre y precio del primer producto. |
| | `test_ordenar_productos[...]` ×4 | Ordenamiento por nombre (A-Z, Z-A) y por precio (ascendente y descendente). |
| | `test_imagenes_distintas_por_producto_problem_user` | **Defecto conocido (BUG-001)**, marcado como falla esperada (`xfail`). |
| `test_carrito.py` | `test_agregar_primer_producto_al_carrito` | El contador pasa de 0 a 1 y el producto aparece en el carrito con el mismo precio. |
| | `test_agregar_varios_productos` | Agrega los productos de `checkout.json` y verifica el contador y el contenido. |
| | `test_quitar_producto_del_carrito` | Quitar un producto actualiza la lista y el contador. |
| `test_checkout.py` | `test_compra_completa` | **Flujo de punta a punta**: productos → carrito → datos → resumen (valida subtotal, impuesto y total) → confirmación "Thank you for your order!". |
| | `test_checkout_con_datos_incompletos[...]` ×3 | **Negativo**: sin nombre, sin apellido o sin código postal muestra el error y no avanza. |

### API – JSONPlaceholder (12 pruebas)

| Archivo | Prueba | Método | Qué valida |
|---|---|---|---|
| `test_posts.py` | `test_obtener_post_por_id` | GET | 200, tipo de contenido JSON y estructura del post. |
| | `test_listar_todos_los_posts` | GET | 100 posts, estructura de cada uno e ids únicos. |
| | `test_filtrar_posts_por_usuario` | GET | El filtro `?userId=1` devuelve solo posts de ese usuario. |
| | `test_obtener_post_inexistente` | GET | **Error:** 404 con cuerpo vacío. |
| | `test_crear_post[...]` ×2 | POST | 201 y post creado (parametrizado con `api_posts.json`, incluye caracteres especiales). |
| | `test_actualizar_post` | PUT | 200 y datos actualizados. |
| | `test_eliminar_post` | DELETE | 200 con cuerpo vacío. |
| `test_usuarios.py` | `test_obtener_usuario_con_datos_anidados` | GET | Estructura con objetos anidados (dirección, empresa) y email válido. |
| | `test_obtener_usuario_inexistente` | GET | **Error:** 404. |
| | `test_flujo_usuario_posts_comentarios` | GET ×3 | **Encadenado:** usuario → sus posts → comentarios del primer post. |
| | `test_crear_post_para_usuario_existente` | GET + POST | **Encadenado:** crea un post usando los datos de un usuario obtenido antes. |

> JSONPlaceholder simula las escrituras: POST, PUT y DELETE responden como si funcionaran, pero no guardan cambios. Por eso el encadenamiento se hace con datos que la API sí devuelve.

### Datos de prueba

Los datos están fuera del código, en `datos/`:

- **CSV** (`login_casos.csv`): cada fila es un caso de login con el resultado esperado. `@pytest.mark.parametrize` genera una prueba por fila.
- **JSON** (`checkout.json`, `api_posts.json`, `usuarios.json`): productos, compradores, datos inválidos y cuerpos de peticiones.

## ⚙️ Instalación de dependencias

Requisitos: **Python 3.10 o superior** y **Google Chrome**. Firefox o Edge también sirven. No hace falta descargar drivers, porque Selenium los gestiona solo.

```bash
# 1. Clonar el repositorio
git clone https://github.com/LeandroEzequielVignoni/proyecto-final-automation-testing-leandro-vignoni.git
cd proyecto-final-automation-testing-leandro-vignoni

# 2. Crear y activar un entorno virtual (recomendado)
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux / macOS

# 3. Instalar dependencias
pip install -r requirements.txt
```

## ▶️ Cómo ejecutar las pruebas

Desde la raíz del proyecto:

```bash
pytest
```

Este comando ejecuta **todas** las pruebas y genera automáticamente `reports/reporte.html` y `reports/ejecucion.log`. Las opciones del reporte ya están configuradas en `pytest.ini`.

Otras formas de ejecutarlas:

| Comando | Qué ejecuta |
|---|---|
| `pytest -m ui` | Solo las pruebas de UI |
| `pytest -m api` | Solo las pruebas de API |
| `pytest -m smoke` | Pruebas rápidas de los flujos principales |
| `pytest -m negativo` | Escenarios de error (checkout incompleto, acceso sin sesión, 404 de la API) |
| `pytest tests/ui/test_checkout.py` | Un archivo |
| `pytest -k login` | Las pruebas cuyo nombre contiene "login" |
| `pytest --headless` | Sin abrir la ventana del navegador |
| `pytest --navegador firefox` | Con otro navegador (`chrome`, `firefox` o `edge`) |

Variables de entorno opcionales: `BASE_URL`, `API_BASE_URL` y `TIEMPO_ESPERA` (segundos de las esperas explícitas, 10 por defecto).

## 📊 Cómo interpretar los reportes

Después de cada ejecución, la carpeta `reports/` contiene:

### 1. `reporte.html` (abrir con doble clic)

- **Encabezado / Environment:** fecha, versión de Python, sitio y API probados, navegador y si se usó el modo headless.
- **Summary:** cantidad total de pruebas y duración. Las casillas de colores filtran la tabla por estado:
  - 🟢 **Passed:** la prueba pasó.
  - 🔴 **Failed:** una validación no se cumplió. Es un posible defecto o un cambio en el sitio.
  - 🟠 **Expected failures (XFailed):** falla esperada por un **defecto conocido y documentado** (ver BUG-001). No cuenta como error del framework.
  - 🔴 **Errors:** la prueba no pudo ejecutarse, por ejemplo porque el sitio no responde o falló la preparación.
- **Tabla de resultados:** cada fila muestra el estado, el nombre de la prueba (con el caso de datos entre corchetes, por ejemplo `test_login[usuario_bloqueado]`), una **descripción** en lenguaje simple, la **duración** y enlaces.
- **Al hacer clic en una fila** se despliega el detalle: el error exacto (valor esperado contra obtenido), los logs paso a paso de esa prueba y, si es de UI y falló, la **captura de pantalla** del momento del error junto con la URL donde estaba el navegador.

### 2. `ejecucion.log`

Registro cronológico de toda la ejecución. Para cada prueba muestra `INICIO DEL TEST`, cada paso (páginas abiertas, clics, textos escritos, productos agregados, peticiones HTTP con su código de estado y tiempo de respuesta), `RESULTADO` con la duración y, si falló, el `Detalle del error`. Para depurar una falla, buscá el nombre del test en este archivo.

### 3. `screenshots/`

Capturas tomadas automáticamente cuando una prueba de UI falla. El nombre incluye la prueba, el motivo y la fecha y hora, por ejemplo:

```
test_compra_completa_FALLO_2026-12-03_18-45-10.png
test_imagenes_distintas_por_producto_problem_user_BUG_CONOCIDO_2026-12-03_18-44-02.png
```

### En GitHub Actions

En la pestaña **Actions** del repositorio se ve cada ejecución (✅ o ❌). Al entrar en una, en **Artifacts** se descarga `reportes-de-pruebas` con el reporte HTML, el log y las capturas.

## 🔄 Integración continua (GitHub Actions)

El workflow `.github/workflows/pruebas.yml` se ejecuta en cada **push** (en cualquier rama), en cada **pull request** y también a mano desde la pestaña Actions. Sus pasos son: instalar Python y las dependencias, ejecutar todas las pruebas en modo headless y guardar la carpeta `reports/` como artefacto, incluso si alguna prueba falla.

## 🌿 Flujo de trabajo con Git

Cada funcionalidad se desarrolló en su propia rama y luego se fusionó con `main`:

| Rama | Contenido |
|---|---|
| `feature/estructura-base` | Configuración, utilidades y datos |
| `feature/page-objects` | Clases del Page Object Model |
| `feature/pruebas-ui` | Pruebas de interfaz |
| `feature/pruebas-api` | Cliente HTTP y pruebas de API |
| `feature/reportes-y-logs` | Capturas en fallos, reporte HTML y logging |
| `feature/ci-github-actions` | Workflow de integración continua |
| `docs/documentacion` | README y documentación QA |
