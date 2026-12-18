SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS supplies (
    id INTEGER PRIMARY KEY,
    code TEXT UNIQUE,
    name TEXT NOT NULL UNIQUE,
    unit TEXT DEFAULT '',
    stock REAL NOT NULL DEFAULT 0,
    minimum REAL NOT NULL DEFAULT 0,
    category TEXT DEFAULT '',
    description TEXT DEFAULT '',
    available INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS categories (
    domain TEXT NOT NULL,
    name TEXT NOT NULL,
    PRIMARY KEY (domain, name)
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category TEXT DEFAULT '',
    available INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS options (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    parent_id INTEGER REFERENCES options(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    price REAL NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS recipes (
    option_id INTEGER NOT NULL REFERENCES options(id) ON DELETE CASCADE,
    supply_id INTEGER NOT NULL REFERENCES supplies(id),
    quantity REAL NOT NULL CHECK(quantity > 0),
    PRIMARY KEY (option_id, supply_id)
);

CREATE TABLE IF NOT EXISTS extras (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    price REAL NOT NULL DEFAULT 0,
    category TEXT DEFAULT '',
    available INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS extra_recipes (
    extra_id INTEGER NOT NULL REFERENCES extras(id) ON DELETE CASCADE,
    supply_id INTEGER NOT NULL REFERENCES supplies(id),
    quantity REAL NOT NULL CHECK(quantity > 0),
    PRIMARY KEY (extra_id, supply_id)
);

CREATE TABLE IF NOT EXISTS product_extras (
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    extra_id INTEGER NOT NULL REFERENCES extras(id),
    PRIMARY KEY (product_id, extra_id)
);

CREATE TABLE IF NOT EXISTS promos (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    price REAL NOT NULL DEFAULT 0,
    category TEXT DEFAULT '',
    available INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS promo_items (
    promo_id INTEGER NOT NULL REFERENCES promos(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL,
    variant TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity > 0)
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY,
    number TEXT UNIQUE,
    client TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    date TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    variant TEXT DEFAULT '',
    extras TEXT DEFAULT '{}',
    unit_price REAL NOT NULL DEFAULT 0,
    quantity INTEGER NOT NULL DEFAULT 1,
    bundle TEXT DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS order_consumption (
    order_item_id INTEGER NOT NULL REFERENCES order_items(id) ON DELETE CASCADE,
    supply_id INTEGER NOT NULL,
    quantity REAL NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_options_product ON options(product_id);
CREATE INDEX IF NOT EXISTS idx_recipes_option ON recipes(option_id);
CREATE INDEX IF NOT EXISTS idx_order_items_order ON order_items(order_id);
CREATE INDEX IF NOT EXISTS idx_order_consumption_item ON order_consumption(order_item_id);
"""

SCHEMA_VERSION = 1
