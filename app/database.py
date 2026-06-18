"""
Capa de base de datos para AUREA.

Define el esquema SQLite (colecciones, productos, variantes, imágenes y pedidos)
y expone utilidades de conexión. El generador estático (build.py) lee de aquí
para producir el sitio HTML/CSS/JS.
"""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "store.db"

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS collections (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    handle      TEXT UNIQUE NOT NULL,
    title       TEXT NOT NULL,
    subtitle    TEXT,
    description TEXT,
    hero_image  TEXT,
    position    INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS products (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    handle           TEXT UNIQUE NOT NULL,
    title            TEXT NOT NULL,
    collection_id    INTEGER NOT NULL,
    price            REAL NOT NULL,
    compare_at_price REAL,
    material         TEXT,
    description      TEXT,
    story            TEXT,
    badge            TEXT,            -- 'Novedad', 'Edición limitada', etc.
    featured         INTEGER DEFAULT 0,
    position         INTEGER DEFAULT 0,
    FOREIGN KEY (collection_id) REFERENCES collections(id)
);

CREATE TABLE IF NOT EXISTS product_images (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    src        TEXT NOT NULL,
    alt        TEXT,
    position   INTEGER DEFAULT 0,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

CREATE TABLE IF NOT EXISTS variants (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    option_name TEXT NOT NULL,        -- 'Talla', 'Acabado'...
    value      TEXT NOT NULL,         -- '52', 'Oro amarillo'...
    price      REAL,                  -- NULL => hereda precio del producto
    sku        TEXT,
    available  INTEGER DEFAULT 1,
    position   INTEGER DEFAULT 0,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Pedidos simulados del checkout (se rellenan desde un endpoint opcional o
-- quedan como referencia del modelo de datos para un backend real).
CREATE TABLE IF NOT EXISTS orders (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    reference   TEXT UNIQUE NOT NULL,
    email       TEXT NOT NULL,
    full_name   TEXT NOT NULL,
    address     TEXT,
    city        TEXT,
    postal_code TEXT,
    country     TEXT,
    subtotal    REAL NOT NULL,
    shipping    REAL NOT NULL,
    total       REAL NOT NULL,
    items_json  TEXT NOT NULL,
    created_at  TEXT DEFAULT (datetime('now'))
);
"""


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path = DB_PATH, reset: bool = False) -> sqlite3.Connection:
    """Crea el esquema. Si reset=True, borra la base existente primero."""
    if reset and db_path.exists():
        db_path.unlink()
    conn = get_connection(db_path)
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


# ---------------------------------------------------------------------------
# Consultas de lectura usadas por el generador
# ---------------------------------------------------------------------------
def all_collections(conn):
    return conn.execute(
        "SELECT * FROM collections ORDER BY position, id"
    ).fetchall()


def collection_by_handle(conn, handle):
    return conn.execute(
        "SELECT * FROM collections WHERE handle = ?", (handle,)
    ).fetchone()


def products_in_collection(conn, collection_id):
    return conn.execute(
        "SELECT * FROM products WHERE collection_id = ? ORDER BY position, id",
        (collection_id,),
    ).fetchall()


def all_products(conn):
    return conn.execute(
        "SELECT * FROM products ORDER BY position, id"
    ).fetchall()


def featured_products(conn, limit=8):
    return conn.execute(
        "SELECT * FROM products WHERE featured = 1 ORDER BY position, id LIMIT ?",
        (limit,),
    ).fetchall()


def product_by_handle(conn, handle):
    return conn.execute(
        "SELECT * FROM products WHERE handle = ?", (handle,)
    ).fetchone()


def images_for_product(conn, product_id):
    return conn.execute(
        "SELECT * FROM product_images WHERE product_id = ? ORDER BY position, id",
        (product_id,),
    ).fetchall()


def variants_for_product(conn, product_id):
    return conn.execute(
        "SELECT * FROM variants WHERE product_id = ? ORDER BY position, id",
        (product_id,),
    ).fetchall()
