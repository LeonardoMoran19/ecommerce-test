"""
Módulo que define todos los esquemas de datos (schemas) Pydantic.

Estos esquemas son utilizados para validar la entrada de datos (peticiones) 
y serializar la salida de datos (respuestas) de la API, asegurando la 
estructura y los tipos de datos correctos.
"""
from pydantic import BaseModel, EmailStr
from typing import List, Optional, ForwardRef
from datetime import datetime

ProductResponse = ForwardRef('ProductResponse')
CategoryResponse = ForwardRef('CategoryResponse')


class UserCreate(BaseModel):
    """
    Esquema para la creación de un nuevo usuario.

    Define los campos requeridos para el registro de un usuario.
    """
    email: EmailStr
    """La dirección de correo electrónico del usuario. Debe ser un formato de email válido."""
    password: str
    """La contraseña del usuario (será hasheada antes de su almacenamiento)."""
    full_name: Optional[str] = None
    """Nombre completo opcional del usuario."""
    is_admin: bool = False
    """Indica si el usuario tiene privilegios de administrador. Por defecto es False."""

class UserResponse(BaseModel):
    """
    Esquema de respuesta para los datos de un usuario.

    Excluye la contraseña hasheada y añade información de la base de datos.
    """
    id: int
    """Identificador único del usuario."""
    email: EmailStr
    """Dirección de correo electrónico del usuario."""
    full_name: Optional[str] = None
    """Nombre completo opcional del usuario."""
    is_admin: bool
    """Indica si el usuario es administrador."""
    created_at: datetime | None = None
    """Marca de tiempo de la creación del registro."""
    updated_at: datetime | None = None
    """Marca de tiempo de la última actualización del registro."""

    class Config:
        orm_mode = True
        """Habilita el modo ORM para permitir la asignación directa desde modelos de SQLAlchemy."""

class Token(BaseModel):
    """
    Esquema de respuesta para la autenticación JWT.

    Contiene el token de acceso y el tipo de token (e.g., "bearer").
    """
    access_token: str
    """El token de acceso JWT generado."""
    token_type: str
    """El tipo de token, usualmente 'bearer'."""

class CategoryBase(BaseModel):
    """
    Esquema base para los datos de una categoría.
    """
    name: str
    """Nombre de la categoría."""
    description: Optional[str] = None
    """Descripción opcional de la categoría."""

class CategoryCreate(CategoryBase):
    """
    Esquema para la creación de una nueva categoría.
    
    Hereda los campos de CategoryBase.
    """
    pass

class CategoryResponse(CategoryBase):
    """
    Esquema de respuesta completa para una categoría.

    Incluye el ID, las relaciones (lista de productos) y las marcas de tiempo.
    """
    id: int
    """Identificador único de la categoría."""
    products: List[ProductResponse] = []
    """Lista de productos asociados a esta categoría."""
    created_at: datetime | None = None
    """Marca de tiempo de la creación del registro."""
    updated_at: datetime | None = None
    """Marca de tiempo de la última actualización del registro."""

    class Config:
        orm_mode = True
        """Habilita el modo ORM para permitir la asignación directa desde modelos de SQLAlchemy."""


class ProductBase(BaseModel):
    """
    Esquema base para los datos de un producto.
    """
    name: str
    """Nombre del producto."""
    description: Optional[str] = None
    """Descripción opcional del producto."""
    price: float
    """Precio unitario del producto."""
    stock: Optional[int] = 0
    """Cantidad de unidades disponibles en stock. Por defecto es 0."""

class ProductCreate(ProductBase):
    """
    Esquema para la creación de un nuevo producto.

    Añade el campo necesario para la relación de la categoría.
    """
    category_id: int
    """Identificador de la categoría a la que pertenece el producto."""

class ProductResponse(ProductBase):
    """
    Esquema de respuesta completa para un producto.

    Incluye el ID y las marcas de tiempo de la base de datos.
    """
    id: int
    """Identificador único del producto."""
    category_id: int
    """Identificador de la categoría a la que pertenece el producto."""
    created_at: datetime | None = None
    """Marca de tiempo de la creación del registro."""
    updated_at: datetime | None = None
    """Marca de tiempo de la última actualización del registro."""

    class Config:
        orm_mode = True
        """Habilita el modo ORM para permitir la asignación directa desde modelos de SQLAlchemy."""


class CartItemCreate(BaseModel):
    """
    Esquema para agregar un producto al carrito de compras.
    """
    product_id: int
    """Identificador del producto a añadir al carrito."""
    quantity: int = 1
    """Cantidad de unidades del producto a añadir. Por defecto es 1."""

class CartItemResponse(BaseModel):
    """
    Esquema de respuesta para un ítem del carrito de compras.
    """
    id: int
    """Identificador único del ítem del carrito."""
    product_id: int
    """Identificador del producto en el ítem."""
    quantity: int
    """Cantidad del producto en el carrito."""
    product: Optional[ProductResponse] = None
    """Datos detallados del producto asociado (opcional para evitar recursividad infinita)."""

    class Config:
        orm_mode = True
        """Habilita el modo ORM para permitir la asignación directa desde modelos de SQLAlchemy."""

class CartResponse(BaseModel):
    """
    Esquema de respuesta para el carrito completo de un usuario.
    """
    id: int
    """Identificador único del carrito (generalmente corresponde al ID del usuario en modelos de relación uno a uno)."""
    user_id: int
    """Identificador del usuario propietario del carrito."""
    items: List[CartItemResponse] = []
    """Lista de todos los ítems que componen el carrito."""

    class Config:
        orm_mode = True
        """Habilita el modo ORM para permitir la asignación directa desde modelos de SQLAlchemy."""


class InvoiceItem(BaseModel):
    """
    Esquema de respuesta para un ítem dentro de una factura.

    Incluye campos calculados como el subtotal y el nombre del producto para la visualización.
    """
    product_id: int
    """Identificador del producto facturado."""
    product_name: str
    """Nombre del producto en el momento de la facturación."""
    unit_price: float
    """Precio unitario del producto en el momento de la facturación."""
    quantity: int
    """Cantidad del producto facturado."""
    subtotal: float
    """Costo total de este ítem (unit_price * quantity)."""

    class Config:
        orm_mode = True
        """Habilita el modo ORM para permitir la asignación directa desde modelos de SQLAlchemy."""

class Invoice(BaseModel):
    """
    Esquema de respuesta completa para una factura.

    Representa el resumen de una compra completada.
    """
    id: int
    """Identificador único de la factura."""
    total: float
    """Monto total de la factura."""
    items: List[InvoiceItem]
    """Lista de ítems detallados incluidos en la factura."""
    created_at: datetime | None = None
    """Marca de tiempo de la creación del registro (fecha de la compra)."""
    updated_at: datetime | None = None
    """Marca de tiempo de la última actualización del registro."""

    class Config:
        orm_mode = True
        """Habilita el modo ORM para permitir la asignación directa desde modelos de SQLAlchemy."""

class AdminStats(BaseModel):
    """
    Esquema de respuesta para las estadísticas del panel de administración.
    """
    total_users: int
    """Número total de usuarios registrados."""
    total_products: int
    """Número total de productos en el inventario."""
    total_invoices: int
    """Número total de facturas emitidas."""
    total_sales: float
    """Suma del total de todas las facturas (ventas totales)."""
    last_invoice_date: datetime | None = None
    """Fecha y hora de la última factura emitida."""

CategoryResponse.model_rebuild()