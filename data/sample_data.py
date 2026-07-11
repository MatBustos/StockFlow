import sqlite3
import logging
from models.category import Category
from models.product import Product
from models.order import Order, OrderItem
from repositories.category_repo import CategoryRepository
from repositories.product_repo import ProductRepository
from repositories.order_repo import OrderRepository

logger = logging.getLogger(__name__)

SAMPLE_CATEGORIES = [
    ("Electrónica", "Dispositivos y accesorios electrónicos"),
    ("Periféricos", "Periféricos de computadora"),
    ("Almacenamiento", "Dispositivos de almacenamiento"),
    ("Cables", "Cables y adaptadores"),
    ("Oficina", "Artículos de oficina"),
]

SAMPLE_PRODUCTS = [
    ("Mouse Inalámbrico", "WM-001", 29.99, 3, 10, "Periféricos", "Mouse inalámbrico ergonómico con receptor USB"),
    ("Teclado Mecánico", "KB-042", 74.99, 5, 10, "Periféricos", "Teclado mecánico RGB con switches azules"),
    ("Cable USB-C 2m", "USB-007", 9.99, 2, 15, "Cables", "Cable USB-C a USB-C de alta velocidad"),
    ('Monitor 24"', "MON-200", 199.99, 25, 5, "Electrónica", "Monitor IPS Full HD con entrada HDMI"),
    ("Disco Rígido 1TB", "HD-100", 49.99, 50, 10, "Almacenamiento", "Disco rígido interno SATA de 3.5 pulgadas"),
    ("SSD 512GB", "SSD-050", 89.99, 30, 10, "Almacenamiento", "Disco sólido NVMe M.2"),
    ("Webcam HD", "WC-010", 59.99, 0, 5, "Electrónica", "Webcam 1080p con micrófono incorporado"),
    ("Mouse Pad XL", "MP-003", 14.99, 100, 20, "Periféricos", "Mouse pad extendido para escritorio 900x400mm"),
    ("Cable HDMI 3m", "HDMI-03", 12.99, 45, 15, "Cables", "Cable HDMI 2.0 de alta velocidad"),
    ("Lámpara LED Escritorio", "DL-050", 34.99, 8, 10, "Oficina", "Lámpara LED ajustable con puerto de carga USB"),
    ("Auriculares Inalámbricos", "WH-020", 64.99, 15, 8, "Electrónica", "Auriculares Bluetooth over-ear con cancelación de ruido"),
    ("Hub USB 4 Puertos", "UH-004", 19.99, 35, 10, "Cables", "Hub USB 3.0 con 4 puertos"),
    ("Soporte para Laptop", "LS-010", 39.99, 20, 5, "Oficina", "Soporte ajustable de aluminio para laptop"),
    ("Cubierta Webcam", "WC-001", 4.99, 200, 50, "Electrónica", "Cubierta deslizante de privacidad para webcam, pack x3"),
    ("Regleta Eléctrica", "PS-006", 24.99, 40, 10, "Electrónica", "Regleta con 6 Tomas y puertos USB"),
]


def populate_sample_data(conn: sqlite3.Connection) -> None:
    cat_repo = CategoryRepository(conn)
    product_repo = ProductRepository(conn)
    order_repo = OrderRepository(conn)

    if product_repo.count() > 0:
        logger.info("La base de datos ya contiene datos. Omitiendo carga de datos de ejemplo.")
        return

    logger.info("Cargando datos de ejemplo...")

    cat_map = {}
    for name, desc in SAMPLE_CATEGORIES:
        cat = Category(name=name, description=desc)
        cat.id = cat_repo.insert(cat)
        cat_map[name] = cat.id
        logger.info(f"  Categoría creada: {name}")

    for name, sku, price, stock, reorder, cat_name, desc in SAMPLE_PRODUCTS:
        product = Product(
            name=name,
            sku=sku,
            unit_price=price,
            stock_quantity=stock,
            reorder_level=reorder,
            category_id=cat_map.get(cat_name),
            description=desc,
        )
        product.id = product_repo.insert(product)
        logger.info(f"  Producto creado: {name} (SKU: {sku})")

    sample_orders = [
        ("Distribuidora Norte", [("WM-001", 10), ("KB-042", 5), ("USB-007", 20)], "confirmed"),
        ("Tecnología Sur S.A.", [("MON-200", 2), ("HDMI-03", 2)], "confirmed"),
        ("Comercial Centro", [("HD-100", 10), ("SSD-050", 5), ("USB-007", 30)], "confirmed"),
        ("Startup Digital", [("WC-010", 3), ("MP-003", 10)], "pending"),
        ("Oficinas del Plata", [("DL-050", 4), ("LS-010", 2)], "confirmed"),
    ]

    for customer, items_data, status in sample_orders:
        order_items = []
        total = 0.0
        for sku, qty in items_data:
            product = product_repo.get_by_sku(sku)
            if product:
                line_total = product.unit_price * qty
                order_items.append(OrderItem(
                    product_id=product.id,
                    quantity=qty,
                    unit_price=product.unit_price,
                    line_total=line_total,
                ))
                total += line_total

        if order_items:
            from utils.formatters import generate_order_number
            order = Order(
                order_number=generate_order_number(),
                customer_name=customer,
                status=status,
                total_amount=round(total, 2),
                items=order_items,
            )
            order_repo.insert(order)
            logger.info(f"  Pedido creado: {order.order_number} para {customer} (${total:.2f})")

            if status == "confirmed":
                for item in order_items:
                    product = product_repo.get_by_id(item.product_id)
                    if product:
                        new_qty = max(0, product.stock_quantity - item.quantity)
                        product_repo.update_stock(product.id, new_qty)

    logger.info("Carga de datos de ejemplo completada.")
