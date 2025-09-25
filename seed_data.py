"""
Módulo de inicialización de la base de datos (seeding).

Contiene funciones para limpiar la base de datos, generar datos de prueba 
(usuarios, categorías y productos) y poblar la base de datos para el desarrollo 
y las pruebas.
"""
from database import SessionLocal, engine
import models
from passlib.context import CryptContext
from typing import List, Dict, Any


models.Base.metadata.create_all(bind=engine)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """
    Genera el hash de una contraseña utilizando el contexto de hashing configurado.

    :param password: La contraseña en texto plano a hashear.
    :type password: str
    :return: La contraseña hasheada.
    :rtype: str
    """
    return pwd_context.hash(password)


with SessionLocal() as db:
    """
    Bloque que limpia todas las tablas de la base de datos al inicio.

    Esta operación es destructiva y elimina todos los datos existentes.
    """
    db.query(models.CartItem).delete()
    db.query(models.InvoiceItem).delete()
    db.query(models.Invoice).delete()
    db.query(models.Product).delete()
    db.query(models.Category).delete()
    db.query(models.User).delete()
    db.commit()


def generate_categories() -> List[str]:
    """
    Genera una lista de nombres de categorías de productos de prueba.

    :return: Una lista de strings con los nombres de las categorías.
    :rtype: List[str]
    """
    return [
        "Electrónica",
        "Hogar y Cocina",
        "Ropa y Accesorios",
        "Deportes y Fitness",
        "Libros y Revistas",
        "Juguetes y Juegos",
        "Herramientas y Bricolaje",
        "Salud y Belleza",
        "Automotriz",
        "Arte y Papelería",
    ]


def generate_products(category_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Genera una lista estructurada de datos de productos de prueba.

    Asigna productos a las categorías utilizando los IDs proporcionados 
    y ajusta el stock basándose en el precio para simular escasez de 
    artículos caros.

    :param category_data: Diccionario con nombres de categorías como claves y sus IDs de BD como valores.
    :type category_data: Dict[str, Any]
    :return: Una lista de diccionarios, donde cada diccionario representa un producto a crear.
    :rtype: List[Dict[str, Any]]
    """
    
    all_products = []
    product_templates = {
        "Electrónica": [
            ("Smartphone X Pro", 1299.99), ("Laptop Gaming RTX 4080", 2599.50), ("Auriculares Bluetooth ANC 2.0", 249.00),
            ("Smartwatch Serie 9", 399.00), ("Cámara Mirrorless 4K", 1850.00), ("Teclado Mecánico RGB", 99.99),
            ("Mouse Inalámbrico Vertical", 45.00), ("Monitor Curvo Ultrawide 34\"", 699.00), ("Disco SSD Externo 2TB", 149.99),
            ("Router WiFi 6E Mesh", 210.00), ("Tablet Pro 11 Pulgadas", 799.00), ("Altavoz Inteligente Premium", 150.00),
            ("Batería Externa 20000mAh", 60.00), ("Lápiz Óptico Profesional", 110.00), ("Base de Carga Inalámbrica Triple", 75.00),
            ("Gafas de Realidad Virtual", 550.00), ("MicroSD Extreme 512GB", 89.99), ("Proyector Portátil Mini", 320.00),
            ("Cable HDMI 2.1 (3m)", 25.00), ("Webcam 4K con Micrófono", 135.00)
        ],
        "Hogar y Cocina": [
            ("Batidora de Alta Potencia", 75.50), ("Set de Sartenes Antiadherentes (10 pzas)", 120.00), ("Aspiradora Robot con Mapeo", 450.00),
            ("Manta Eléctrica Doble", 85.00), ("Cafetera Espresso Automática", 299.00), ("Licuadora de Vaso Individual", 49.99),
            ("Horno Tostador de Convección", 95.00), ("Juego de Cubiertos (24 pzas)", 65.00), ("Báscula Digital de Cocina", 22.50),
            ("Olla de Cocción Lenta Programable", 70.00), ("Purificador de Aire HEPA", 180.00), ("Vajilla de Porcelana (4 Servicios)", 110.00),
            ("Máquina para Hacer Pan", 150.00), ("Toallas de Baño Algodón Egipcio (Set)", 55.00), ("Set de Cuchillos Profesionales", 130.00),
            ("Termo Inteligente (500ml)", 35.00), ("Difusor de Aromas Ultrasónico", 39.99), ("Escritorio Ergonómico Ajustable", 420.00),
            ("Lámpara de Pie LED", 60.00), ("Organizador de Nevera (Set)", 30.00)
        ],
        "Ropa y Accesorios": [
            ("Jeans Slim Fit Elásticos", 59.99), ("Sudadera con Capucha Algodón Orgánico", 45.00), ("Chaqueta de Cuero Sintético Clásica", 99.90),
            ("Zapatillas Deportivas Running", 110.00), ("Reloj Clásico de Cuero", 150.00), ("Vestido Midi Flores", 70.00),
            ("Camisa de Lino Manga Larga", 40.00), ("Pantalón Chino Casual", 55.00), ("Bufanda de Lana Cachemira", 35.00),
            ("Gorra de Béisbol Ajustable", 18.00), ("Billetera de Cuero Genuino", 50.00), ("Cinturón Reversible", 30.00),
            ("Gafas de Sol Polarizadas", 65.00), ("Calcetines Invisibles (6 pares)", 15.00), ("Abrigo de Invierno Acolchado", 140.00),
            ("Traje de Baño Entero", 48.00), ("Mochila Urbana Antirrobo", 80.00), ("Botas de Senderismo Impermeables", 125.00),
            ("Pijama de Seda (Set)", 79.99), ("Collar con Dije de Plata", 42.00)
        ],
        "Deportes y Fitness": [
            ("Esterilla de Yoga Premium Antideslizante", 30.00), ("Mancuernas Ajustables de 20kg (Par)", 180.00), ("Botella de Agua Aislada 1L Acero", 25.00),
            ("Bicicleta de Montaña R29", 650.00), ("Monitor de Ritmo Cardíaco GPS", 165.00), ("Cuerda para Saltar de Velocidad", 15.00),
            ("Bandas de Resistencia (Set de 5)", 28.00), ("Guantes de Levantamiento de Pesas", 20.00), ("Balón de Fútbol Talla 5", 35.00),
            ("Gafas de Natación Anti-Vaho", 18.00), ("Reloj Deportivo Multideporte", 210.00), ("Kit de Primeros Auxilios Deportivo", 40.00),
            ("Rodillo de Espuma para Masajes", 22.00), ("Bolsa de Deporte con Compartimento para Zapatos", 55.00), ("Protein Powder 2kg Vainilla", 75.00),
            ("Barra de Dominadas para Puerta", 45.00), ("Set de Tenis de Mesa (2 raquetas)", 38.00), ("Caminadora Plegable Motorizada", 899.00),
            ("Capa Base Térmica (Superior)", 50.00), ("Medidor de Presión Arterial Portátil", 60.00)
        ],
        "Libros y Revistas": [
            ("Best Seller Ficción Histórica", 18.50), ("Libro de Cocina Vegana Gourmet", 22.00), ("Revista Mensual de Ciencia", 8.99),
            ("Atlas Mundial Deluxe Ilustrado", 45.00), ("Novela de Misterio Tapa Dura Edición Limitada", 15.75), ("Libro de Autoayuda Financiera", 20.00),
            ("Enciclopedia de Animales Salvajes", 55.00), ("Biografía de Innovadores Modernos", 19.99), ("Manga Popular Volumen 1", 12.50),
            ("Guía de Viajes Europa 2024", 28.00), ("Libro para Colorear Adultos", 10.99), ("Set de Poesía Clásica (4 Tomos)", 60.00),
            ("Manual de Programación Python", 35.00), ("Libro Infantil con Sonidos", 14.00), ("Cuentos de Terror Clásico (Antología)", 17.50),
            ("Revista de Moda y Tendencias (Anual)", 49.99), ("Diccionario Inglés-Español Grande", 32.00), ("Cómic de Superhéroes (Edición Especial)", 25.00),
            ("Libro sobre Historia del Arte", 40.00), ("Novela Romántica Best Seller", 16.99)
        ],
        "Juguetes y Juegos": [
            ("Set de Bloques de Construcción (1000 pzas)", 55.00), ("Drone con Cámara HD y GPS", 130.00), ("Juego de Mesa Estrategia Épica", 40.00),
            ("Peluche Gigante de Oso Polar", 60.00), ("Pista de Autos a Control Remoto Pro", 75.00), ("Muñeca Articulada Coleccionable", 30.00),
            ("Robot Interactivo Programable", 95.00), ("Rompecabezas 3D de Monumento Famoso", 25.00), ("Set de Magia Profesional", 45.00),
            ("Pistola de Agua Eléctrica", 20.00), ("Instrumento Musical de Juguete (Piano)", 50.00), ("Kit de Ciencia para Niños", 35.00),
            ("Figuras de Acción Colección (Set)", 65.00), ("Juego de Cartas Familiar", 15.00), ("Arcos y Flechas para Exterior", 28.00),
            ("Casa de Muñecas de Madera", 110.00), ("Carro a Escala Metálico", 12.00), ("Consola Retro Mini con 600 Juegos", 85.00),
            ("Slime Kit para Crear", 18.00), ("Disfraces de Superhéroe Infantil", 39.99)
        ],
        "Herramientas y Bricolaje": [
            ("Taladro Percutor Inalámbrico 20V", 115.00), ("Caja de Herramientas Completa (150 pzas)", 45.00), ("Set de Destornilladores de Precisión", 25.00),
            ("Sierra Circular de Mesa", 190.00), ("Medidor Láser de Distancia 100m", 80.00), ("Lijadora Orbital Eléctrica", 65.00),
            ("Llave Ajustable de Cromo Vanadio", 18.00), ("Set de Brocas para Madera y Metal", 30.00), ("Pistola de Silicona Caliente", 15.00),
            ("Nivel Láser Autonivelante", 95.00), ("Cutter Retráctil de Seguridad", 8.00), ("Pinza Amperimétrica Digital", 50.00),
            ("Escalera Plegable de Aluminio (3m)", 140.00), ("Tornillo de Banco de Trabajo", 70.00), ("Máscara de Soldar Automática", 88.00),
            ("Kit de Soldadura Electrónica", 35.00), ("Guantes de Trabajo Reforzados", 12.00), ("Miniamoladora Angular", 79.99),
            ("Cinta Métrica de 8 Metros", 10.00), ("Organizador de Piezas Pequeñas", 22.00)
        ],
        "Salud y Belleza": [
            ("Crema Antiedad Noche con Retinol", 49.99), ("Kit de Maquillaje Profesional Completo", 70.00), ("Termómetro Digital Infrarrojo", 25.00),
            ("Cepillo de Dientes Eléctrico Sónico Avanzado", 55.00), ("Perfume EDP Floral", 120.00), ("Protector Solar SPF 50 Facial", 28.00),
            ("Mascarillas Faciales de Arcilla (Set de 5)", 30.00), ("Secador de Pelo Iónico Profesional", 75.00), ("Kit de Manicura y Pedicura", 40.00),
            ("Sérum de Vitamina C Iluminador", 35.00), ("Cortaúñas de Acero Inoxidable (Set)", 15.00), ("Espejo de Aumento LED", 45.00),
            ("Afeitadora Eléctrica Recargable", 60.00), ("Báscula de Baño de Vidrio Inteligente", 52.00), ("Suplemento Vitamínico Multivitamínico (90 cápsulas)", 33.00),
            ("Cepillo para Cabello de Cerdas Naturales", 20.00), ("Jabón Artesanal Exfoliante (Pack de 3)", 18.00), ("Crema Hidratante Corporal", 24.00),
            ("Venda Elástica Deportiva (3 Rollos)", 16.00), ("Dispensador de Jabón Automático", 38.00)
        ],
        "Automotriz": [
            ("Cargador de Batería Inteligente 12V", 55.00), ("Kit de Limpieza Interior Premium", 35.00), ("Cámara de Retroceso HD con Pantalla", 85.00),
            ("Aceite Sintético 5W-30 (5L)", 40.00), ("Funda para Asientos Universales de Cuero PU", 65.00), ("Juego de Alfombras de Goma (4 pzas)", 50.00),
            ("Arrancador de Batería Portátil", 110.00), ("Kit de Reparación de Neumáticos de Emergencia", 45.00), ("Ambientador de Coche Larga Duración", 15.00),
            ("Sistema de Monitoreo de Presión de Neumáticos (TPMS)", 70.00), ("Pulidora Orbital para Coche", 90.00), ("Líquido Limpiaparabrisas (4L)", 12.00),
            ("Parasol Retráctil para Parabrisas", 20.00), ("Cable de Puente Reforzado", 58.00), ("Portabicicletas para Techo (2 bicis)", 135.00),
            ("Aspiradora de Coche Inalámbrica", 49.99), ("Kit de Bombillas LED para Faros", 68.00), ("Organizador de Maletero Plegable", 30.00),
            ("Gato Hidráulico de Carretilla (2 Ton)", 82.00), ("Sellador de Neumáticos", 25.00)
        ],
        "Arte y Papelería": [
            ("Set de Acuarelas Profesionales (48 colores)", 38.00), ("Cuaderno de Bocetos A4 Tapa Dura", 12.00), ("Plumas de Gel Metálicas (12 pzas)", 18.00),
            ("Lienzo Grande 100x70cm (Triple Imprimación)", 25.00), ("Set de Pinceles de Artista Premium", 30.00), ("Caja de Lápices de Colores Polychromos (36)", 65.00),
            ("Bloque de Papel Acuarela Texturizado", 22.00), ("Rotuladores Caligrafía (Set de 10)", 28.00), ("Caballete de Mesa Plegable", 40.00),
            ("Set de Óleos Esenciales (12 tubos)", 55.00), ("Kit de Grabado en Linóleo", 45.00), ("Agenda 2025 Planificador Diario", 19.99),
            ("Grapadora de Uso Pesado", 17.00), ("Resmas de Papel A4 (500 hojas)", 7.50), ("Tijeras de Precisión (Set de 3)", 14.00),
            ("Plumillas de Tinta Recargables", 26.00), ("Tablero de Dibujo con Pinza", 15.00), ("Arcilla para Modelar (1kg)", 10.50),
            ("Set de Pegamentos y Adhesivos", 21.00), ("Etiquetas Adhesivas Blancas (500 pzas)", 11.00)
        ]
    }
    for cat_name, category_id in category_data.items():
        template = product_templates.get(cat_name, [])
        for i, (name, price) in enumerate(template):
            stock = (i + 1) * 5 
            
            if price > 500:
                 stock = max(1, (i + 1)) 
            
            all_products.append({
                "name": name, 
                "description": f"Producto de alta calidad: {name} de la categoría {cat_name}.",
                "price": price, 
                "stock": stock, 
                "category_id": category_id
            })
            
    return all_products


def seed():
    """
    Función principal para poblar la base de datos con datos de prueba.

    Crea un usuario administrador por defecto, genera y almacena todas 
    las categorías y luego genera y almacena una lista de productos 
    asignados a esas categorías.
    """
    db = SessionLocal()

    if not db.query(models.User).filter(models.User.email == "admin@test.com").first():
        user = models.User(
            email="admin@test.com",
            hashed_password=get_password_hash("admin123"),
            full_name="Admin Test",
            is_admin = True
        )
        db.add(user)

    category_names = generate_categories()
    for cat_name in category_names:
        if not db.query(models.Category).filter(models.Category.name == cat_name).first():
            db.add(models.Category(name=cat_name, description=f"Artículos relacionados con {cat_name}."))
    db.flush()

    category_data = {}
    for cat in db.query(models.Category).all():
        category_data[cat.name] = cat.id

    products_to_create = generate_products(category_data)
    
    for prod in products_to_create:
        db.add(models.Product(**prod))
    
    db.commit()
    db.close()

if __name__ == "__main__":
    """
    Punto de entrada del script. Ejecuta la función de siembra de datos.
    """
    seed()