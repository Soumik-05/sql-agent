"""
Database layer: builds the dummy ERP SQLite database and exposes a
LangChain SQLDatabase connection to it.
"""

import os
import sqlite3
from langchain_community.utilities import SQLDatabase

from .config import settings

SCHEMA = """
DROP TABLE IF EXISTS delivery_status;
DROP TABLE IF EXISTS invoices;
DROP TABLE IF EXISTS purchase_orders;
DROP TABLE IF EXISTS sales_orders;
DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS suppliers;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    company TEXT,
    email TEXT,
    city TEXT,
    state TEXT
);

CREATE TABLE suppliers (
    supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    contact_person TEXT,
    email TEXT,
    city TEXT,
    reliability_score REAL
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    category TEXT,
    unit_price REAL,
    supplier_id INTEGER REFERENCES suppliers(supplier_id),
    spec_summary TEXT
);

CREATE TABLE inventory (
    inventory_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER REFERENCES products(product_id),
    warehouse TEXT,
    quantity_available INTEGER,
    reorder_level INTEGER,
    last_updated TEXT
);

CREATE TABLE sales_orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER REFERENCES customers(customer_id),
    product_id INTEGER REFERENCES products(product_id),
    quantity INTEGER,
    order_date TEXT,
    status TEXT
);

CREATE TABLE purchase_orders (
    po_id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER REFERENCES suppliers(supplier_id),
    product_id INTEGER REFERENCES products(product_id),
    quantity INTEGER,
    po_date TEXT,
    expected_delivery TEXT,
    status TEXT
);

CREATE TABLE invoices (
    invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER REFERENCES sales_orders(order_id),
    amount REAL,
    issue_date TEXT,
    due_date TEXT,
    paid INTEGER
);

CREATE TABLE delivery_status (
    delivery_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER REFERENCES sales_orders(order_id),
    courier TEXT,
    tracking_number TEXT,
    current_location TEXT,
    estimated_arrival TEXT
);
"""

SEED_DATA = """
INSERT INTO customers (name, company, email, city, state) VALUES
('Rohan Mehta', 'Mehta Engineering Works', 'rohan@mehtaeng.com', 'Pune', 'Maharashtra'),
('Anita Sharma', 'Sharma Auto Components', 'anita@sharmaauto.com', 'Chennai', 'Tamil Nadu'),
('Vikram Rao', 'Rao Industrial Supplies', 'vikram@raoindustrial.com', 'Bengaluru', 'Karnataka'),
('Priya Nair', 'Nair Fabrication Pvt Ltd', 'priya@nairfab.com', 'Kochi', 'Kerala'),
('Suresh Iyer', 'Iyer Machine Tools', 'suresh@iyertools.com', 'Coimbatore', 'Tamil Nadu');

INSERT INTO suppliers (name, contact_person, email, city, reliability_score) VALUES
('SteelCore Metals', 'Amit Desai', 'amit@steelcore.com', 'Ahmedabad', 8.5),
('Precision Alloys Ltd', 'Kavita Joshi', 'kavita@precisionalloys.com', 'Nagpur', 9.1),
('BrassWorks India', 'Manoj Pillai', 'manoj@brassworks.com', 'Kolkata', 7.2),
('EliteSeal Rubber Co', 'Farah Khan', 'farah@eliteseal.com', 'Vadodara', 8.9);

INSERT INTO products (name, category, unit_price, supplier_id, spec_summary) VALUES
('Deep Groove Ball Bearing 6205', 'Bearings', 245.00, 1, 'Bore 25mm, OD 52mm, width 15mm, rated for 12000 RPM'),
('Mechanical Face Seal MS-12', 'Seals', 610.00, 4, 'Silicon carbide face, EPDM elastomer, max temp 120C'),
('Brass Gate Valve 2 inch', 'Valves', 890.00, 3, 'PN16 rated, threaded ends, max pressure 16 bar'),
('Taper Roller Bearing 30205', 'Bearings', 320.00, 2, 'Bore 25mm, OD 52mm, angular contact, heavy load'),
('O-Ring Kit NBR 50pc', 'Seals', 150.00, 4, 'Nitrile rubber, assorted sizes, temp range -30C to 100C'),
('Stainless Ball Valve 1 inch', 'Valves', 540.00, 3, 'SS316 body, PTFE seat, max pressure 20 bar');

INSERT INTO inventory (product_id, warehouse, quantity_available, reorder_level, last_updated) VALUES
(1, 'Warehouse A - Pune', 480, 100, '2026-08-10'),
(2, 'Warehouse B - Chennai', 65, 50, '2026-08-12'),
(3, 'Warehouse A - Pune', 210, 80, '2026-08-09'),
(4, 'Warehouse C - Bengaluru', 30, 50, '2026-08-14'),
(5, 'Warehouse B - Chennai', 900, 200, '2026-08-11'),
(6, 'Warehouse C - Bengaluru', 120, 60, '2026-08-13');

INSERT INTO sales_orders (customer_id, product_id, quantity, order_date, status) VALUES
(1, 1, 50, '2026-08-01', 'Delivered'),
(2, 3, 20, '2026-08-05', 'Shipped'),
(3, 2, 10, '2026-08-07', 'Pending'),
(4, 5, 100, '2026-08-08', 'Delivered'),
(5, 4, 15, '2026-08-10', 'Pending'),
(1, 6, 25, '2026-08-12', 'Shipped'),
(2, 1, 40, '2026-08-14', 'Pending');

INSERT INTO purchase_orders (supplier_id, product_id, quantity, po_date, expected_delivery, status) VALUES
(1, 1, 500, '2026-07-20', '2026-08-05', 'Received'),
(2, 4, 200, '2026-08-01', '2026-08-20', 'In Transit'),
(3, 3, 300, '2026-07-25', '2026-08-10', 'Received'),
(4, 2, 100, '2026-08-05', '2026-08-25', 'Ordered');

INSERT INTO invoices (order_id, amount, issue_date, due_date, paid) VALUES
(1, 12250.00, '2026-08-01', '2026-08-15', 1),
(2, 17800.00, '2026-08-05', '2026-08-20', 0),
(3, 6100.00, '2026-08-07', '2026-08-21', 0),
(4, 15000.00, '2026-08-08', '2026-08-22', 1),
(5, 4800.00, '2026-08-10', '2026-08-24', 0);

INSERT INTO delivery_status (order_id, courier, tracking_number, current_location, estimated_arrival) VALUES
(2, 'BlueDart', 'BD1029384756', 'Chennai Hub', '2026-08-16'),
(6, 'Delhivery', 'DL9384756123', 'Pune Sorting Center', '2026-08-17');
"""


def build_database(db_path: str = None) -> str:
    """Create (or rebuild) the SQLite ERP database. Returns the db path."""
    db_path = db_path or settings.db_path
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(SCHEMA)
        conn.executescript(SEED_DATA)
        conn.commit()
    finally:
        conn.close()
    return db_path


def get_database(db_path: str = None) -> SQLDatabase:
    """Return a LangChain SQLDatabase connection to the ERP database."""
    db_path = db_path or settings.db_path
    if not os.path.exists(db_path):
        raise FileNotFoundError(
            f"No database found at {db_path}. Run `python main.py --build-db` first."
        )
    return SQLDatabase.from_uri(f"sqlite:///{db_path}")
