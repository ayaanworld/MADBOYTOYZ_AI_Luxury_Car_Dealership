"""
MADBOYTOYZ - SQLite Database Module
Handles all database operations for the luxury car dealership.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "madboytoyz.db")


def get_connection():
    """Return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Initialize all database tables."""
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS vehicles (
            vehicle_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            brand           TEXT NOT NULL,
            model_name      TEXT NOT NULL,
            full_model_name TEXT,
            year            INTEGER,
            purchase_price  REAL,
            selling_price   REAL,
            kms_driven      REAL,
            fuel_type       TEXT,
            city            TEXT,
            condition_      TEXT DEFAULT 'Good',
            transmission    TEXT DEFAULT 'Manual',
            exterior_colour TEXT DEFAULT 'Not Specified',
            availability    TEXT DEFAULT 'Available',
            image_url       TEXT,
            source          TEXT DEFAULT 'Manual',
            date_added      TEXT DEFAULT (date('now'))
        );

        CREATE TABLE IF NOT EXISTS customers (
            customer_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name       TEXT NOT NULL,
            phone           TEXT,
            email           TEXT,
            city            TEXT,
            budget          REAL,
            preferred_brand TEXT,
            preferred_model TEXT,
            enquiry_date    TEXT DEFAULT (date('now')),
            enquiry_status  TEXT DEFAULT 'Open',
            notes           TEXT
        );

        CREATE TABLE IF NOT EXISTS enquiries (
            enquiry_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id     INTEGER REFERENCES customers(customer_id) ON DELETE CASCADE,
            vehicle_id      INTEGER REFERENCES vehicles(vehicle_id) ON DELETE SET NULL,
            enquiry_date    TEXT DEFAULT (date('now')),
            follow_up_date  TEXT,
            status          TEXT DEFAULT 'Open',
            notes           TEXT
        );

        CREATE TABLE IF NOT EXISTS sales (
            sale_id         INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id      INTEGER REFERENCES vehicles(vehicle_id) ON DELETE SET NULL,
            customer_id     INTEGER REFERENCES customers(customer_id) ON DELETE SET NULL,
            sale_date       TEXT DEFAULT (date('now')),
            purchase_cost   REAL NOT NULL,
            selling_price   REAL NOT NULL,
            gross_profit    REAL GENERATED ALWAYS AS (selling_price - purchase_cost) STORED,
            payment_status  TEXT DEFAULT 'Pending',
            notes           TEXT
        );

        CREATE TABLE IF NOT EXISTS test_drives (
            td_id           INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id     INTEGER REFERENCES customers(customer_id) ON DELETE CASCADE,
            vehicle_id      INTEGER REFERENCES vehicles(vehicle_id) ON DELETE CASCADE,
            scheduled_date  TEXT,
            status          TEXT DEFAULT 'Scheduled',
            notes           TEXT
        );

        CREATE TABLE IF NOT EXISTS inventory_history (
            history_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id      INTEGER REFERENCES vehicles(vehicle_id) ON DELETE CASCADE,
            action          TEXT,
            action_date     TEXT DEFAULT (datetime('now')),
            details         TEXT
        );
    """)

    conn.commit()
    conn.close()


# ── Vehicles ─────────────────────────────────────────────────────────────────

def add_vehicle(data: dict) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO vehicles (brand, model_name, full_model_name, year, purchase_price,
            selling_price, kms_driven, fuel_type, city, condition_, transmission,
            exterior_colour, availability, image_url, source)
        VALUES (:brand,:model_name,:full_model_name,:year,:purchase_price,
                :selling_price,:kms_driven,:fuel_type,:city,:condition_,:transmission,
                :exterior_colour,:availability,:image_url,:source)
    """, data)
    vid = cur.lastrowid
    # log history
    cur.execute("INSERT INTO inventory_history (vehicle_id, action, details) VALUES (?,?,?)",
                (vid, "Added", f"Vehicle {data.get('brand')} {data.get('model_name')} added"))
    conn.commit()
    conn.close()
    return vid


def get_all_vehicles():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM vehicles ORDER BY date_added DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_vehicle_by_id(vehicle_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM vehicles WHERE vehicle_id=?", (vehicle_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def update_vehicle(vehicle_id: int, data: dict):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE vehicles SET brand=:brand, model_name=:model_name,
            full_model_name=:full_model_name, year=:year, purchase_price=:purchase_price,
            selling_price=:selling_price, kms_driven=:kms_driven, fuel_type=:fuel_type,
            city=:city, condition_=:condition_, transmission=:transmission,
            exterior_colour=:exterior_colour, availability=:availability,
            image_url=:image_url
        WHERE vehicle_id=:vehicle_id
    """, {**data, "vehicle_id": vehicle_id})
    cur.execute("INSERT INTO inventory_history (vehicle_id, action, details) VALUES (?,?,?)",
                (vehicle_id, "Updated", "Vehicle record updated"))
    conn.commit()
    conn.close()


def delete_vehicle(vehicle_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM vehicles WHERE vehicle_id=?", (vehicle_id,))
    conn.commit()
    conn.close()


def get_inventory_count():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM vehicles")
    count = cur.fetchone()[0]
    conn.close()
    return count


def get_available_vehicles():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM vehicles WHERE availability='Available' ORDER BY brand")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_total_inventory_value():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COALESCE(SUM(selling_price),0) FROM vehicles WHERE availability='Available'")
    val = cur.fetchone()[0]
    conn.close()
    return val


# ── Customers ─────────────────────────────────────────────────────────────────

def add_customer(data: dict) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO customers (full_name, phone, email, city, budget,
            preferred_brand, preferred_model, enquiry_date, enquiry_status, notes)
        VALUES (:full_name,:phone,:email,:city,:budget,
                :preferred_brand,:preferred_model,:enquiry_date,:enquiry_status,:notes)
    """, data)
    cid = cur.lastrowid
    conn.commit()
    conn.close()
    return cid


def get_all_customers():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM customers ORDER BY enquiry_date DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_customer_by_id(customer_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM customers WHERE customer_id=?", (customer_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def update_customer(customer_id: int, data: dict):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE customers SET full_name=:full_name, phone=:phone, email=:email,
            city=:city, budget=:budget, preferred_brand=:preferred_brand,
            preferred_model=:preferred_model, enquiry_status=:enquiry_status, notes=:notes
        WHERE customer_id=:customer_id
    """, {**data, "customer_id": customer_id})
    conn.commit()
    conn.close()


def delete_customer(customer_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM customers WHERE customer_id=?", (customer_id,))
    conn.commit()
    conn.close()


def get_customer_count():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM customers")
    count = cur.fetchone()[0]
    conn.close()
    return count


# ── Enquiries ─────────────────────────────────────────────────────────────────

def add_enquiry(data: dict) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO enquiries (customer_id, vehicle_id, enquiry_date, follow_up_date, status, notes)
        VALUES (:customer_id,:vehicle_id,:enquiry_date,:follow_up_date,:status,:notes)
    """, data)
    eid = cur.lastrowid
    conn.commit()
    conn.close()
    return eid


def get_all_enquiries():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT e.*, c.full_name, c.phone,
               v.brand || ' ' || v.model_name AS vehicle_name
        FROM enquiries e
        LEFT JOIN customers c ON e.customer_id = c.customer_id
        LEFT JOIN vehicles v ON e.vehicle_id = v.vehicle_id
        ORDER BY e.enquiry_date DESC
    """)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def update_enquiry_status(enquiry_id: int, status: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE enquiries SET status=? WHERE enquiry_id=?", (status, enquiry_id))
    conn.commit()
    conn.close()


def get_pending_enquiries_count():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM enquiries WHERE status='Open'")
    count = cur.fetchone()[0]
    conn.close()
    return count


# ── Sales ─────────────────────────────────────────────────────────────────────

def record_sale(data: dict) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO sales (vehicle_id, customer_id, sale_date, purchase_cost,
            selling_price, payment_status, notes)
        VALUES (:vehicle_id,:customer_id,:sale_date,:purchase_cost,
                :selling_price,:payment_status,:notes)
    """, data)
    sid = cur.lastrowid
    # Mark vehicle as sold
    cur.execute("UPDATE vehicles SET availability='Sold' WHERE vehicle_id=?", (data["vehicle_id"],))
    cur.execute("INSERT INTO inventory_history (vehicle_id, action, details) VALUES (?,?,?)",
                (data["vehicle_id"], "Sold", f"Sold on {data.get('sale_date')}"))
    conn.commit()
    conn.close()
    return sid


def get_all_sales():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.*, c.full_name AS customer_name,
               v.brand || ' ' || v.model_name AS vehicle_name,
               v.brand, v.year
        FROM sales s
        LEFT JOIN customers c ON s.customer_id = c.customer_id
        LEFT JOIN vehicles v ON s.vehicle_id = v.vehicle_id
        ORDER BY s.sale_date DESC
    """)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_sales_count():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM sales")
    count = cur.fetchone()[0]
    conn.close()
    return count


def get_total_profit():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COALESCE(SUM(gross_profit),0) FROM sales")
    val = cur.fetchone()[0]
    conn.close()
    return val
