"""
Módulo principal para la API de FastAPI.

Define la configuración de la aplicación, las funciones de utilidad para autenticación y 
la gestión de la base de datos, así como todos los endpoints (rutas) para la gestión 
de usuarios, productos, carrito de compras, facturación y administración.
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from passlib.context import CryptContext
from typing import List
from datetime import datetime, timedelta
from fastapi.security import APIKeyHeader
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func
import models
import schemas
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

SECRET_KEY = "secret123"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
api_key_header = APIKeyHeader(name="Authorization", auto_error=False)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_db():
    """
    Dependencia generadora de sesión de base de datos.

    Crea una sesión de base de datos local, la proporciona y luego se asegura de
    cerrarla al finalizar la solicitud.

    :yield: Una sesión de SQLAlchemy.
    :rtype: Session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifica si una contraseña en texto plano coincide con una contraseña hasheada.

    :param plain_password: La contraseña en texto plano proporcionada por el usuario.
    :type plain_password: str
    :param hashed_password: La contraseña hasheada almacenada en la base de datos.
    :type hashed_password: str
    :return: True si las contraseñas coinciden, False en caso contrario.
    :rtype: bool
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Genera el hash de una contraseña utilizando el contexto de hashing configurado.

    :param password: La contraseña en texto plano a hashear.
    :type password: str
    :return: La contraseña hasheada.
    :rtype: str
    """
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Crea un token de acceso JWT codificado.

    El token incluye los datos proporcionados y la marca de tiempo de expiración.

    :param data: Un diccionario con los datos a incluir en el payload del token (e.g., {"sub": user_email}).
    :type data: dict
    :param expires_delta: Duración opcional de la validez del token. Si es None, por defecto son 15 minutos.
    :type expires_delta: timedelta | None
    :return: El token de acceso JWT codificado.
    :rtype: str
    """
    to_encode = data.copy()
    expire = datetime.now() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": int(expire.timestamp())})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_user_by_email(db: Session, email: str) -> models.User | None:
    """
    Obtiene un usuario de la base de datos por su dirección de correo electrónico.

    :param db: La sesión de base de datos de SQLAlchemy.
    :type db: Session
    :param email: La dirección de correo electrónico del usuario a buscar.
    :type email: str
    :return: El objeto modelo User si se encuentra, None en caso contrario.
    :rtype: models.User | None
    """
    return db.query(models.User).filter(models.User.email == email).first()


def authenticate_user(db: Session, email: str, password: str) -> models.User | None:
    """
    Autentica un usuario verificando su email y contraseña hasheada.

    :param db: La sesión de base de datos de SQLAlchemy.
    :type db: Session
    :param email: La dirección de correo electrónico del usuario.
    :type email: str
    :param password: La contraseña en texto plano proporcionada.
    :type password: str
    :return: El objeto modelo User si la autenticación es exitosa, None en caso contrario.
    :rtype: models.User | None
    """
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


def get_current_user(token: str = Depends(api_key_header), db: Session = Depends(get_db)) -> models.User:
    """
    Dependencia que recupera y valida el usuario a partir del token JWT.

    Extrae el token del encabezado 'Authorization', lo decodifica y busca el usuario
    correspondiente en la base de datos.

    :param token: El token JWT del encabezado 'Authorization'.
    :type token: str
    :param db: La sesión de base de datos inyectada por la dependencia get_db.
    :type db: Session
    :raises HTTPException: Con estado 401 si el token no es válido o el usuario no existe.
    :return: El objeto modelo User del usuario autenticado.
    :rtype: models.User
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar el token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not token:
        raise credentials_exception
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = get_user_by_email(db, email)
    if user is None:
        raise credentials_exception
    return user


def format_invoice_response(invoice: models.Invoice) -> schemas.Invoice:
    """
    Función de ayuda para formatear un objeto modelo Invoice a su esquema de respuesta.

    Convierte la estructura interna del modelo de factura y sus ítems asociados
    a un esquema de respuesta público (schemas.Invoice).

    :param invoice: El objeto modelo Invoice a formatear.
    :type invoice: models.Invoice
    :return: El objeto de esquema Invoice.
    :rtype: schemas.Invoice
    """
    return schemas.Invoice(
        id=invoice.id,
        total=invoice.total,
        created_at=invoice.created_at,
        updated_at=invoice.updated_at,
        items=[
            schemas.InvoiceItem(
                product_id=inv_item.product.id,
                product_name=inv_item.product.name,
                unit_price=inv_item.product.price,
                quantity=inv_item.quantity,
                subtotal=inv_item.quantity * inv_item.product.price,
            )
            for inv_item in invoice.items
        ],
    )


def get_current_admin_user(current_user: models.User = Depends(get_current_user)) -> models.User:
    """
    Dependencia que verifica si el usuario autenticado es un administrador.

    Utiliza `get_current_user` y verifica el campo `is_admin`.

    :param current_user: El objeto modelo User del usuario autenticado.
    :type current_user: models.User
    :raises HTTPException: Con estado 403 si el usuario no es administrador.
    :return: El objeto modelo User si es un administrador.
    :rtype: models.User
    """
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Solo administradores")
    return current_user

@app.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)) -> models.User:
    """
    Registra un nuevo usuario en el sistema.

    Hashea la contraseña y crea una nueva entrada en la tabla de Usuarios.

    :param user: Los datos de creación del usuario (email, full_name, password).
    :type user: schemas.UserCreate
    :param db: La sesión de base de datos.
    :type db: Session
    :raises HTTPException: Con estado 400 si el email ya está registrado.
    :return: El objeto User creado (sin la contraseña hasheada).
    :rtype: models.User
    """
    db_user = get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El usuario ya existe")
    hashed_password = get_password_hash(user.password)
    new_user = models.User(
        email=user.email,
        full_name=user.full_name,
        hashed_password=hashed_password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/token", response_model=schemas.Token)
def token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> dict:
    """
    Genera un token de acceso JWT para un usuario.

    Requiere credenciales (username/email y password) en formato OAuth2 (form-data).

    :param form_data: Objeto de formulario que contiene el email (username) y la contraseña.
    :type form_data: OAuth2PasswordRequestForm
    :param db: La sesión de base de datos.
    :type db: Session
    :raises HTTPException: Con estado 401 si las credenciales son incorrectas.
    :return: Un diccionario con el token de acceso y el tipo de token ("bearer").
    :rtype: dict
    """
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales incorrectas")
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.email}, expires_delta=access_token_expires)
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/me", response_model=schemas.UserResponse)
def read_users_me(current_user: models.User = Depends(get_current_user)) -> models.User:
    """
    Obtiene la información del usuario autenticado actualmente.

    :param current_user: El objeto modelo User inyectado por la dependencia get_current_user.
    :type current_user: models.User
    :return: El objeto User del usuario autenticado.
    :rtype: models.User
    """
    return current_user


@app.get("/categories", response_model=list[schemas.CategoryResponse])
def list_categories(db: Session = Depends(get_db)) -> list[models.Category]:
    """
    Lista todas las categorías de productos disponibles.

    :param db: La sesión de base de datos.
    :type db: Session
    :return: Una lista de objetos modelo Category.
    :rtype: list[models.Category]
    """
    return db.query(models.Category).all()


@app.get("/categories/{category_id}/products", response_model=list[schemas.ProductResponse])
def get_products_by_category(category_id: int, db: Session = Depends(get_db)) -> list[models.Product]:
    """
    Obtiene todos los productos asociados a una categoría específica.

    :param category_id: El ID de la categoría.
    :type category_id: int
    :param db: La sesión de base de datos.
    :type db: Session
    :raises HTTPException: Con estado 404 si la categoría no es encontrada.
    :return: Una lista de objetos modelo Product.
    :rtype: list[models.Product]
    """
    category = db.query(models.Category).filter(models.Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Categoría no encontrada")
    return category.products


@app.get("/products/", response_model=List[schemas.ProductResponse])
def get_products(db: Session = Depends(get_db)) -> list[models.Product]:
    """
    Lista todos los productos disponibles en el inventario.

    :param db: La sesión de base de datos.
    :type db: Session
    :return: Una lista de objetos modelo Product.
    :rtype: list[models.Product]
    """
    return db.query(models.Product).all()


@app.get("/products/search", response_model=list[schemas.ProductResponse])
def search_products(q: str = "", db: Session = Depends(get_db)) -> list[models.Product]:
    """
    Busca productos por nombre (case-insensitive).

    Si el parámetro de consulta 'q' está vacío, devuelve una lista vacía.

    :param q: El término de búsqueda para filtrar productos por nombre.
    :type q: str
    :param db: La sesión de base de datos.
    :type db: Session
    :return: Una lista de objetos modelo Product que coinciden con el término de búsqueda.
    :rtype: list[models.Product]
    """
    if not q:
        return []
    products = db.query(models.Product).filter(models.Product.name.ilike(f"%{q}%")).all()
    return products


@app.post("/cart/add", response_model=schemas.CartItemResponse)
def add_to_cart(
    item: schemas.CartItemCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
) -> models.CartItem:
    """
    Agrega un producto al carrito de compras del usuario actual o incrementa su cantidad.

    :param item: Los datos del ítem del carrito a agregar (product_id, quantity).
    :type item: schemas.CartItemCreate
    :param db: La sesión de base de datos.
    :type db: Session
    :param current_user: El objeto User inyectado del usuario autenticado.
    :type current_user: models.User
    :raises HTTPException: Con estado 404 si el producto no existe.
    :return: El objeto CartItem actualizado o recién creado.
    :rtype: models.CartItem
    """
    product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    
    db_item = db.query(models.CartItem).filter(
        models.CartItem.user_id == current_user.id,
        models.CartItem.product_id == item.product_id
    ).first()
    
    if db_item:
        db_item.quantity += item.quantity
    else:
        db_item = models.CartItem(user_id=current_user.id, product_id=item.product_id, quantity=item.quantity)
        db.add(db_item)
    
    db.commit()
    db.refresh(db_item)
    return db_item


@app.get("/cart", response_model=list[schemas.CartItemResponse])
def get_cart_items(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[models.CartItem]:
    """
    Obtiene todos los ítems actualmente en el carrito de compras del usuario autenticado.

    :param current_user: El objeto User inyectado del usuario autenticado.
    :type current_user: models.User
    :param db: La sesión de base de datos.
    :type db: Session
    :return: Una lista de objetos modelo CartItem.
    :rtype: list[models.CartItem]
    """
    return db.query(models.CartItem).filter(models.CartItem.user_id == current_user.id).all()


@app.delete("/cart/{product_id}")
def remove_from_cart(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
) -> dict:
    """
    Elimina un ítem específico del carrito de compras del usuario.

    :param product_id: El ID del producto a eliminar del carrito.
    :type product_id: int
    :param db: La sesión de base de datos.
    :type db: Session
    :param current_user: El objeto User inyectado del usuario autenticado.
    :type current_user: models.User
    :raises HTTPException: Con estado 404 si el producto no se encuentra en el carrito.
    :return: Un mensaje de confirmación de la eliminación.
    :rtype: dict
    """
    item = db.query(models.CartItem).filter(
        models.CartItem.user_id == current_user.id,
        models.CartItem.product_id == product_id
    ).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="El producto no está en el carrito")
    
    db.delete(item)
    db.commit()
    return {"detail": "Producto eliminado del carrito"}


@app.post("/checkout", response_model=schemas.Invoice)
def checkout(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> schemas.Invoice:
    """
    Procesa el checkout, vaciando el carrito y creando una nueva factura (Invoice).

    Transfiere los ítems del carrito a la factura y calcula el total.

    :param current_user: El objeto User inyectado del usuario autenticado.
    :type current_user: models.User
    :param db: La sesión de base de datos.
    :type db: Session
    :raises HTTPException: Con estado 400 si el carrito está vacío o el total es <= 0.
    :return: El objeto de esquema Invoice de la factura recién creada.
    :rtype: schemas.Invoice
    """
    items = db.query(models.CartItem).filter(models.CartItem.user_id == current_user.id).all()
    if not items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El carrito está vacío")
    total = 0
    for item in items:
        product = item.product 
        if not product:
             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Producto con ID {item.product_id} no encontrado.")
             
        if product.stock < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail=f"Stock insuficiente para '{product.name}'. Stock actual: {product.stock}, solicitado: {item.quantity}"
            )
        product.stock -= item.quantity
        db.add(product) 
        total += item.quantity * product.price
    if total <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Factura inválida: el total debe ser mayor a 0")
    invoice = models.Invoice(user_id=current_user.id, total=total)
    db.add(invoice)
    db.flush() 
    for item in items:
        invoice_item = models.InvoiceItem(
            invoice_id=invoice.id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.product.price
        )
        db.add(invoice_item)
        db.delete(item)
    db.commit()
    db.refresh(invoice)

    return format_invoice_response(invoice)


@app.get("/invoices", response_model=list[schemas.Invoice])
def get_invoices(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[schemas.Invoice]:
    """
    Obtiene una lista de todas las facturas creadas por el usuario autenticado.

    :param current_user: El objeto User inyectado del usuario autenticado.
    :type current_user: models.User
    :param db: La sesión de base de datos.
    :type db: Session
    :return: Una lista de objetos de esquema Invoice.
    :rtype: list[schemas.Invoice]
    """
    invoices = db.query(models.Invoice).filter(models.Invoice.user_id == current_user.id).all()
    return [format_invoice_response(inv) for inv in invoices]


@app.get("/invoices/{invoice_id}", response_model=schemas.Invoice)
def get_invoice(
    invoice_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> schemas.Invoice:
    """
    Obtiene los detalles de una factura específica por su ID, siempre que pertenezca al usuario actual.

    :param invoice_id: El ID de la factura a recuperar.
    :type invoice_id: int
    :param current_user: El objeto User inyectado del usuario autenticado.
    :type current_user: models.User
    :param db: La sesión de base de datos.
    :type db: Session
    :raises HTTPException: Con estado 404 si la factura no existe o no pertenece al usuario.
    :return: El objeto de esquema Invoice de la factura.
    :rtype: schemas.Invoice
    """
    invoice = (
        db.query(models.Invoice)
        .filter(models.Invoice.id == invoice_id, models.Invoice.user_id == current_user.id)
        .first()
    )
    if not invoice:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Factura no encontrada")

    return format_invoice_response(invoice)


@app.post("/admin/create-user", response_model=schemas.UserResponse)
def create_user_as_admin(
    user: schemas.UserCreate,
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(get_current_admin_user)
) -> models.User:
    """
    Crea un nuevo usuario (opcionalmente administrador) desde el panel de administración.

    Ruta solo accesible para usuarios administradores.

    :param user: Los datos de creación del usuario (incluye is_admin opcional).
    :type user: schemas.UserCreate
    :param db: La sesión de base de datos.
    :type db: Session
    :param current_admin: El objeto User inyectado del administrador autenticado.
    :type current_admin: models.User
    :raises HTTPException: Con estado 400 si el email ya existe.
    :return: El objeto User creado.
    :rtype: models.User
    """
    db_user = get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El usuario ya existe")

    hashed_password = get_password_hash(user.password)
    new_user = models.User(
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name,
        is_admin=user.is_admin,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/categories", response_model=schemas.CategoryResponse)
def create_category(
    category: schemas.CategoryCreate,
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(get_current_admin_user),
) -> models.Category:
    """
    Crea una nueva categoría de productos.

    Ruta solo accesible para usuarios administradores.

    :param category: Los datos de la nueva categoría (name, description).
    :type category: schemas.CategoryCreate
    :param db: La sesión de base de datos.
    :type db: Session
    :param current_admin: El objeto User inyectado del administrador autenticado.
    :type current_admin: models.User
    :return: El objeto modelo Category recién creado.
    :rtype: models.Category
    """
    db_category = models.Category(name=category.name, description=category.description)
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category


@app.post("/products", response_model=schemas.ProductResponse)
def create_product(
    product: schemas.ProductCreate,
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(get_current_admin_user),
) -> models.Product:
    """
    Crea un nuevo producto en el inventario.

    Ruta solo accesible para usuarios administradores.

    :param product: Los datos de creación del producto (name, description, price, stock, category_id).
    :type product: schemas.ProductCreate
    :param db: La sesión de base de datos.
    :type db: Session
    :param current_admin: El objeto User inyectado del administrador autenticado.
    :type current_admin: models.User
    :return: El objeto modelo Product recién creado.
    :rtype: models.Product
    """
    db_product = models.Product(
        name=product.name,
        description=product.description,
        price=product.price,
        stock=product.stock,
        category_id=product.category_id,
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@app.get("/admin/stats", response_model=schemas.AdminStats)
def get_admin_stats(
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(get_current_admin_user),
) -> schemas.AdminStats:
    """
    Obtiene estadísticas generales del sistema (usuarios, productos, ventas).

    Ruta solo accesible para usuarios administradores.

    :param db: La sesión de base de datos.
    :type db: Session
    :param current_admin: El objeto User inyectado del administrador autenticado.
    :type current_admin: models.User
    :return: El objeto de esquema AdminStats con las estadísticas del sistema.
    :rtype: schemas.AdminStats
    """
    total_users = db.query(models.User).count()
    total_products = db.query(models.Product).count()
    total_invoices = db.query(models.Invoice).count()
    total_sales = db.query(func.sum(models.Invoice.total)).scalar() or 0
    last_invoice = db.query(models.Invoice).order_by(models.Invoice.created_at.desc()).first()

    return schemas.AdminStats(
        total_users=total_users,
        total_products=total_products,
        total_invoices=total_invoices,
        total_sales=total_sales,
        last_invoice_date=last_invoice.created_at if last_invoice else None
    )

app.mount("/static", StaticFiles(directory="static"), name="static")
"""
Monta una carpeta estática 'static' para servir archivos como imágenes, CSS o JavaScript.

La ruta para acceder a estos archivos es '/static'.
"""