import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DatabaseManager
from models.product import Product
from models.category import Category
from models.order import Order, OrderItem
from models.expense import Expense
from repositories.product_repo import ProductRepository
from repositories.category_repo import CategoryRepository
from repositories.expense_repo import ExpenseRepository
from services.product_service import ProductService
from utils.formatters import generate_order_number


def populate():
    db = DatabaseManager("stockflow.db")
    db.initialize_schema()

    cat_repo = CategoryRepository(db)

    if len(cat_repo.get_all()) > 0:
        print("Los datos de ejemplo ya estan cargados. Borra stockflow.db para reiniciar.")
        return
    product_repo = ProductRepository(db)
    expense_repo = ExpenseRepository(db)

    product_service = ProductService(product_repo, cat_repo)

    categories_data = [
        ("Bebidas", "Gaseosas, aguas, jugos y bebidas alcoholicas"),
        ("Snacks", "Papas fritas, galletitas, frutos secos"),
        ("Golosinas", "Caramelos, chicles, chocolates, alfajores"),
        ("Lacteos", "Leche, yogures, quesos, manteca"),
        ("Panaderia", "Pan, facturas, criollos, medialunas"),
        ("Limpieza", "Detergentes, esponjas, trapos, lavandina"),
        ("Cigarrillos", "Cigarrillos, encendedores, papelillos"),
        ("Bazar", "Velas, pilas, hilo, agujas, tijeras"),
    ]

    cat_ids = {}
    for name, desc in categories_data:
        cid = cat_repo.insert(Category(name=name, description=desc))
        cat_ids[name] = cid

    products_data = [
        ("Coca Cola 500ml", "COCA-500", "Gaseosa cola 500cc", 400, 50, "Bebidas", 10),
        ("Coca Cola 2.25L", "COCA-225", "Gaseosa cola 2.25 litros", 1100, 24, "Bebidas", 6),
        ("Sprite 500ml", "SPR-500", "Gaseosa lima limon 500cc", 400, 30, "Bebidas", 8),
        ("Fanta 500ml", "FAN-500", "Gaseosa naranja 500cc", 400, 20, "Bebidas", 6),
        ("Agua Mineral 500ml", "AGUA-500", "Agua sin gas 500cc", 250, 40, "Bebidas", 10),
        ("Agua Saborizada 1.5L", "AGUA-15S", "Agua saborizada pomelo 1.5L", 650, 18, "Bebidas", 5),
        ("Quilmes 1L", "QUIL-1L", "Cerveza rubia 1 litro", 800, 24, "Bebidas", 8),
        ("Brahma 1L", "BRA-1L", "Cerveza rubia 1 litro", 750, 24, "Bebidas", 8),
        ("Vino Tinto Bodegon", "VIN-TINTO", "Vino tinto 750cc", 600, 12, "Bebidas", 4),
        ("Fernet Branca 750ml", "FER-750", "Fernet Branca 750cc", 3200, 6, "Bebidas", 2),
        ("Papas Fritas Lays 150g", "LAYS-150", "Papas fritas clasicas", 900, 20, "Snacks", 6),
        ("Papas Fritas Dia 100g", "DIA-PAPAS", "Papas fritas clasicas", 450, 15, "Snacks", 5),
        ("Doritos 140g", "DOR-140", "Nachos sabor queso", 850, 12, "Snacks", 4),
        ("Mani Salado 100g", "MANI-100", "Mani tostado salado", 350, 25, "Snacks", 8),
        ("Palitos 100g", "PAL-100", "Palitos salados clasicos", 280, 18, "Snacks", 6),
        ("Galletitas Oreo", "ORE-117", "Galletitas rellenas 117g", 700, 15, "Golosinas", 5),
        ("Alfajor Jorgito", "JOR-BCO", "Alfajor blanco clasico", 350, 30, "Golosinas", 8),
        ("Alfajor Terrabusi", "TER-TORTA", "Alfajor Torta clasico", 380, 25, "Golosinas", 6),
        ("Turron Arcor", "TUR-ARC", "Turron de mani 25g", 120, 60, "Golosinas", 15),
        ("Chicle Beldent x5", "BEL-X5", "Chicles sin azucar x5u", 250, 40, "Golosinas", 10),
        ("Caramelos Sugus", "SUG-BOL", "Caramelos masticables frutales", 60, 100, "Golosinas", 20),
        ("Chocolate Block 100g", "BLCK-100", "Chocolate Cofler Block 100g", 800, 10, "Golosinas", 3),
        ("Leche La Serenisima 1L", "LECHE-1L", "Leche entera 1 litro", 500, 20, "Lacteos", 5),
        ("Yogur Serenisimo", "YOG-SER", "Yogur bebible frutilla 200cc", 350, 16, "Lacteos", 5),
        ("Queso Cremon 200g", "QCRE-200", "Queso cremoso 200g", 700, 8, "Lacteos", 3),
        ("Manteca 200g", "MANT-200", "Manteca La Serenisima 200g", 850, 10, "Lacteos", 3),
        ("Pan Lactal 500g", "PAN-LAC", "Pan lactal blanco 500g", 600, 12, "Panaderia", 4),
        ("Medialunas x6", "MED-X6", "Medialunas de grasa x6", 400, 15, "Panaderia", 5),
        ("Facturas Surtidas x6", "FACT-X6", "Facturas de manteca surtidas x6", 500, 10, "Panaderia", 4),
        ("Cepillo Dental", "CEP-DEN", "Cepillo dental suave", 250, 8, "Limpieza", 3),
        ("Dentifrico 70g", "DEN-70", "Pasta dental Kolynos 70g", 280, 12, "Limpieza", 4),
        ("Jabon de Tocador", "JAB-TOC", "Jabon de tocador Rexona", 200, 15, "Limpieza", 5),
        ("Detergente 500ml", "DET-500", "Detergente Magistral 500ml", 380, 10, "Limpieza", 3),
        ("Esponja de Acero", "ESP-ACE", "Esponja de acero Virulana", 150, 20, "Limpieza", 5),
        ("Lavandina 1L", "LAV-1L", "Lavandina Ayudin 1 litro", 250, 12, "Limpieza", 4),
        ("Cigarrillos Marlboro Box", "MARL-BOX", "Marlboro Box 20", 1200, 30, "Cigarrillos", 10),
        ("Cigarrillos Philip Morris", "PHIL-BOX", "Philip Morris Box 20", 1100, 25, "Cigarrillos", 8),
        ("Encendedor Bic", "BIC-ENC", "Encendedor Bic clasico", 250, 40, "Cigarrillos", 10),
        ("Papelillos OCB", "OCB-REG", "Papelillos OCB regular", 180, 20, "Cigarrillos", 6),
        ("Velas Blancas x2", "VEL-X2", "Velas blancas de mesa x2", 300, 15, "Bazar", 5),
        ("Pilas AA Duracell x2", "PIL-AA2", "Pilas AA Duracell x2", 750, 10, "Bazar", 3),
        ("Pilas AAA Energizer x2", "PIL-AAA2", "Pilas AAA Energizer x2", 700, 10, "Bazar", 3),
        ("Hilo de Coser", "HIL-COS", "Hilo de coser blanco 200m", 120, 8, "Bazar", 3),
        ("Agujas de Coser x10", "AGU-X10", "Agujas surtidas x10", 200, 6, "Bazar", 2),
    ]

    product_ids = {}
    for name, sku, desc, price, stock, cat_name, reorder in products_data:
        pid = product_service.add_product(Product(
            name=name, sku=sku, description=desc,
            price=price, stock=stock,
            category_id=cat_ids[cat_name],
            reorder_level=reorder,
        ))
        product_ids[name] = pid

    from repositories.order_repo import OrderRepository
    order_repo = OrderRepository(db)

    from datetime import datetime, timedelta

    today = datetime.now()
    order_data = [
        (today - timedelta(days=8), [
            ("Coca Cola 500ml", 2), ("Papas Fritas Lays 150g", 1), ("Alfajor Jorgito", 2),
        ], "confirmed"),
        (today - timedelta(days=7), [
            ("Coca Cola 2.25L", 1), ("Sprite 500ml", 2), ("Doritos 140g", 1),
            ("Turron Arcor", 3), ("Caramelos Sugus", 5),
        ], "confirmed"),
        (today - timedelta(days=7), [
            ("Quilmes 1L", 3), ("Brahma 1L", 2), ("Mani Salado 100g", 2), ("Papas Fritas Dia 100g", 2),
        ], "confirmed"),
        (today - timedelta(days=6), [
            ("Fernet Branca 750ml", 1), ("Coca Cola 2.25L", 2),
        ], "confirmed"),
        (today - timedelta(days=5), [
            ("Cigarrillos Marlboro Box", 2), ("Encendedor Bic", 1),
        ], "confirmed"),
        (today - timedelta(days=5), [
            ("Agua Mineral 500ml", 4), ("Agua Saborizada 1.5L", 2), ("Chicle Beldent x5", 3),
        ], "confirmed"),
        (today - timedelta(days=4), [
            ("Leche La Serenisima 1L", 3), ("Pan Lactal 500g", 2), ("Manteca 200g", 1),
            ("Queso Cremon 200g", 1), ("Medialunas x6", 2),
        ], "confirmed"),
        (today - timedelta(days=3), [
            ("Vino Tinto Bodegon", 2), ("Coca Cola 500ml", 3), ("Papas Fritas Lays 150g", 2),
            ("Mani Salado 100g", 3),
        ], "confirmed"),
        (today - timedelta(days=2), [
            ("Alfajor Terrabusi", 4), ("Chocolate Block 100g", 1), ("Turron Arcor", 5),
            ("Galletitas Oreo", 2),
        ], "confirmed"),
        (today - timedelta(days=2), [
            ("Jabon de Tocador", 2), ("Detergente 500ml", 1), ("Lavandina 1L", 1),
            ("Esponja de Acero", 2),
        ], "confirmed"),
        (today - timedelta(days=1), [
            ("Coca Cola 500ml", 5), ("Sprite 500ml", 3), ("Papas Fritas Lays 150g", 3),
            ("Alfajor Jorgito", 5), ("Caramelos Sugus", 10),
        ], "confirmed"),
        (today - timedelta(days=1), [
            ("Quilmes 1L", 4), ("Papas Fritas Dia 100g", 3), ("Palitos 100g", 2),
        ], "confirmed"),
        (today - timedelta(hours=4), [
            ("Cigarrillos Philip Morris", 2), ("Encendedor Bic", 1), ("Coca Cola 500ml", 1),
        ], "confirmed"),
        (today - timedelta(hours=2), [
            ("Agua Mineral 500ml", 3), ("Alfajor Jorgito", 2), ("Chicle Beldent x5", 4),
            ("Turron Arcor", 5),
        ], "confirmed"),
        (today - timedelta(hours=1), [
            ("Pan Lactal 500g", 1), ("Facturas Surtidas x6", 1), ("Leche La Serenisima 1L", 1),
            ("Yogur Serenisimo", 2),
        ], "confirmed"),
        (today - timedelta(hours=6), [
            ("Pilas AA Duracell x2", 1), ("Velas Blancas x2", 2),
        ], "pending"),
        (today, [
            ("Coca Cola 2.25L", 1), ("Papas Fritas Lays 150g", 2), ("Alfajor Terrabusi", 2),
        ], "pending"),
    ]

    for order_date, items, status in order_data:
        order_items = []
        for prod_name, qty in items:
            prod = product_repo.get_by_id(product_ids.get(prod_name, 0))
            if prod and prod.stock >= qty:
                order_items.append(OrderItem(
                    product_id=prod.id, quantity=qty,
                    unit_price=prod.price, line_total=prod.price * qty,
                    product_name=prod.name,
                ))
        if order_items:
            order = Order(
                order_number=generate_order_number(),
                customer_name="Mostrador",
                order_date=order_date.strftime("%Y-%m-%d %H:%M:%S"),
                status=status,
                total_amount=sum(i.line_total for i in order_items),
                items=order_items,
            )
            order_repo.insert(order)
            if status == "confirmed":
                for item in order_items:
                    product_repo.deduct_stock(item.product_id, item.quantity)

    expenses_data = [
        ("Alquiler local Julio 2026", "Alquiler", 150000, f"{today.year}-07-01", "Pago mensual del local"),
        ("Sueldo empleado Julio 2026", "Salarios", 200000, f"{today.year}-07-01", "Empleado turno tarde"),
        ("Compra mercaderia mayorista", "Insumos", 85000, today.strftime("%Y-%m-%d"), "Reposicion semanal"),
        ("Luz Julio 2026", "Servicios", 18000, f"{today.year}-07-05", "Factura Edenor"),
        ("Gas Julio 2026", "Servicios", 9500, f"{today.year}-07-03", "Factura Metrogas"),
        ("Internet Julio 2026", "Servicios", 6500, f"{today.year}-07-01", "Fibra optica 100mb"),
        ("Flete proveedor", "Transporte", 4500, today.strftime("%Y-%m-%d"), "Envio mercaderia"),
        ("Reparacion heladera", "Mantenimiento", 12000, f"{today.year}-06-28", "Arreglo de compresor"),
        ("Impuestos municipales", "Impuestos", 8500, f"{today.year}-07-02", "Tasa seguridad e higiene"),
        ("Publicidad Instagram", "Marketing", 5000, f"{today.year}-07-06", "Ads promocionados"),
    ]

    for desc, cat, amount, date, notes in expenses_data:
        expense_repo.insert(Expense(
            description=desc, category=cat, amount=amount,
            expense_date=date, notes=notes,
        ))

    print("Datos de ejemplo cargados correctamente:")
    print(f"  - {len(categories_data)} categorias")
    print(f"  - {len(products_data)} productos")
    print(f"  - {len(order_data)} pedidos")
    print(f"  - {len(expenses_data)} gastos")
    print(f"  - Balance de Julio 2026: Ingresos vs Egresos listo para revisar en la app")


if __name__ == "__main__":
    populate()
