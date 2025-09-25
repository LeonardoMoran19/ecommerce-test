"""
Módulo que define todos los modelos de base de datos (tablas) 
utilizando SQLAlchemy Declarative Base.

Cada clase representa una tabla en la base de datos y define sus columnas, 
tipos de datos y relaciones.
"""
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean, func, DateTime
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    """
    Modelo de base de datos para la tabla 'users'.

    Almacena la información de los usuarios del sistema, incluyendo credenciales 
    hasheadas y roles de administrador.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=True)
    hashed_password = Column(String, nullable=False)
    cart_items = relationship("CartItem", back_populates="user")
    invoices = relationship("Invoice", back_populates="user")
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Category(Base):
    """
    Modelo de base de datos para la tabla 'categories'.

    Representa las categorías a las que pueden pertenecer los productos.
    """
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    products = relationship("Product", back_populates="category")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Product(Base):
    """
    Modelo de base de datos para la tabla 'products'.

    Almacena los detalles de los productos disponibles en el inventario.
    """
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    category_id = Column(Integer, ForeignKey("categories.id"))
    category = relationship("Category", back_populates="products")
    cart_items = relationship("CartItem", back_populates="product")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class CartItem(Base):
    """
    Modelo de base de datos para la tabla 'cart_items'.

    Representa un ítem dentro del carrito de compras de un usuario.
    """
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer, default=1)
    user = relationship("User", back_populates="cart_items")
    product = relationship("Product", back_populates="cart_items")


class Invoice(Base):
    """
    Modelo de base de datos para la tabla 'invoices'.

    Registra la información principal de una transacción de compra completada 
    por un usuario.
    """
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    total = Column(Float, nullable=False)
    user = relationship("User", back_populates="invoices")
    items = relationship("InvoiceItem", back_populates="invoice")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class InvoiceItem(Base):
    """
    Modelo de base de datos para la tabla 'invoice_items'.

    Representa un ítem o producto específico dentro de una factura (Invoice).
    """
    __tablename__ = "invoice_items"

    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    unit_price = Column(Float, nullable=False) 
    quantity = Column(Integer, nullable=False)
    invoice = relationship("Invoice", back_populates="items")
    product = relationship("Product")