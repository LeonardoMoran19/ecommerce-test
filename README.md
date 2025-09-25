## 🛍️ Ecommerce API con FastAPI

Este proyecto es una prueba técnica.
Consiste en implementar una API de comercio electrónico con FastAPI, que permite registro/login de usuarios, manejo de productos, carrito de compras y generación de facturas. Además, incluye una interfaz HTML básica para pruebas rápidas.

### 🚀 Tecnologías utilizadas

- Python 3.10+

- FastAPI → Framework principal para la API.

- Uvicorn → Servidor ASGI.

- SQLAlchemy → ORM para base de datos.

- SQLite → Base de datos ligera y portable.

- Passlib + bcrypt → Hash de contraseñas.

- JWT (python-jose) → Autenticación con tokens.

- Pydantic → Validación de datos.

### 📂 Estructura del proyecto
```
ecommerce-test/
├── main.py         # API principal con endpoints
├── models.py       # Modelos SQLAlchemy
├── schemas.py      # Esquemas Pydantic
├── database.py     # Conexión a la base de datos
├── seed_data.py    # Generacion de datos de prueba
├── requirements.txt
├── Procfile        # Arranque en Render
└── static/
    └── index.html  # Interfaz básica en HTML
```

### 🌐 Uso en Render (Deploy)

Probar la API sin instalar nada localmente.

Swagger UI: https://ecommerce-test-5c27.onrender.com/docs

Frontend HTML: https://ecommerce-test-5c27.onrender.com/static/index.html


## 📌 Endpoints principales
### 🔐 Autenticación

`POST /users/register` → Registro de usuario.

`POST /admin/create-user` → Registro de usuario con permisos de admin.

`POST /token` → Login, retorna JWT.

`GET /me` → Perfil del usuario logueado.

`GET /admin/stats` → Registro de usuarios registrados, ventas realizadas, valor vendido. (solo admin)

### 🛒 Productos y categorías

`GET /products` → Listar productos.

`GET /products/search?query=...` → Buscar productos.

`POST /products` → Crear producto (solo admin).

`POST /categories` → Crear categoria (solo admin).

### 🛍️ Carrito

`POST /cart/add` → Agregar producto al carrito.

`GET /cart` → Ver carrito.

`DELETE /cart/{product_id}` → Eliminar item del carrito.

### 🧾 Facturación

`POST /checkout` → Generar factura del carrito.


Devuelve resumen con productos, cantidades, precios y total.

### 🖥️ Interfaz HTML básica

En static/index.html se encuentra un frontend ligero con HTML.
Permite:

- Login de usuario.

- Ver catálogo de productos.

- Agregar productos al carrito.

- Visualizar carrito.

- Generar factura.

## 📌 Notas y valor agregado

- Implementación de roles de usuario (admin/cliente).

- Validaciones extras (stock disponible, email válido).

- Factura detallada con productos, cantidades y total.

- Frontend incluido para pruebas rápidas.

- Deploy en Render para evaluación directa.
