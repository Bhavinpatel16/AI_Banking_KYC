"""
database/database.py
Handles all SQLite database operations for the AI Banking KYC Verification System.
"""

import sqlite3
import hashlib
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "kyc.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def init_db():
    """Create all tables if they don't exist, and seed a default admin."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            dob TEXT,
            gender TEXT,
            mobile TEXT,
            email TEXT,
            address TEXT,
            created_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            document_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            document_type TEXT,
            document_number TEXT,
            front_image_path TEXT,
            back_image_path TEXT,
            extracted_name TEXT,
            extracted_dob TEXT,
            extracted_address TEXT,
            uploaded_at TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS face_verification (
            verification_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            selfie_image_path TEXT,
            match_score REAL,
            verification_status TEXT,
            verification_date TEXT,
            verified_by TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
        )
    """)

    conn.commit()

    # Seed default admin user (username: admin, password: admin123)
    cur.execute("SELECT * FROM admin WHERE username = ?", ("admin",))
    if cur.fetchone() is None:
        cur.execute(
            "INSERT INTO admin (username, password) VALUES (?, ?)",
            ("admin", hash_password("admin123")),
        )
        conn.commit()

    conn.close()


# ---------------- ADMIN ----------------

def verify_admin(username: str, password: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM admin WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    if row is None:
        return False
    return row["password"] == hash_password(password)


# ---------------- CUSTOMERS ----------------

def generate_customer_id() -> str:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) as cnt FROM customers")
    count = cur.fetchone()["cnt"]
    conn.close()
    return f"CUST{count + 1:05d}"


def add_customer(customer_id, name, dob, gender, mobile, email, address):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO customers (customer_id, name, dob, gender, mobile, email, address, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (customer_id, name, dob, gender, mobile, email, address,
          datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()


def get_all_customers():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM customers ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_customer(customer_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def update_customer(customer_id, name, dob, gender, mobile, email, address):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE customers SET name=?, dob=?, gender=?, mobile=?, email=?, address=?
        WHERE customer_id=?
    """, (name, dob, gender, mobile, email, address, customer_id))
    conn.commit()
    conn.close()


def delete_customer(customer_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM documents WHERE customer_id=?", (customer_id,))
    cur.execute("DELETE FROM face_verification WHERE customer_id=?", (customer_id,))
    cur.execute("DELETE FROM customers WHERE customer_id=?", (customer_id,))
    conn.commit()
    conn.close()


def search_customers(keyword: str):
    conn = get_connection()
    cur = conn.cursor()
    like = f"%{keyword}%"
    cur.execute("""
        SELECT * FROM customers
        WHERE name LIKE ? OR mobile LIKE ? OR customer_id LIKE ? OR email LIKE ?
        ORDER BY created_at DESC
    """, (like, like, like, like))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ---------------- DOCUMENTS ----------------

def add_document(customer_id, document_type, document_number, front_path, back_path,
                  extracted_name="", extracted_dob="", extracted_address=""):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO documents (customer_id, document_type, document_number, front_image_path,
            back_image_path, extracted_name, extracted_dob, extracted_address, uploaded_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (customer_id, document_type, document_number, front_path, back_path,
          extracted_name, extracted_dob, extracted_address,
          datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()


def get_documents_by_customer(customer_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM documents WHERE customer_id=? ORDER BY uploaded_at DESC", (customer_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_latest_document(customer_id):
    docs = get_documents_by_customer(customer_id)
    return docs[0] if docs else None


# ---------------- FACE VERIFICATION ----------------

def add_face_verification(customer_id, selfie_path, match_score, status, verified_by="admin"):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO face_verification (customer_id, selfie_image_path, match_score,
            verification_status, verification_date, verified_by)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (customer_id, selfie_path, match_score, status,
          datetime.now().strftime("%Y-%m-%d %H:%M:%S"), verified_by))
    conn.commit()
    conn.close()


def get_verifications_by_customer(customer_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM face_verification WHERE customer_id=? ORDER BY verification_date DESC",
                (customer_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_latest_verification(customer_id):
    v = get_verifications_by_customer(customer_id)
    return v[0] if v else None


def get_all_verifications():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT fv.*, c.name, c.mobile
        FROM face_verification fv
        JOIN customers c ON fv.customer_id = c.customer_id
        ORDER BY fv.verification_date DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def search_verifications(name="", mobile="", doc_number="", status="", date=""):
    conn = get_connection()
    cur = conn.cursor()
    query = """
        SELECT fv.*, c.name, c.mobile, d.document_number
        FROM face_verification fv
        JOIN customers c ON fv.customer_id = c.customer_id
        LEFT JOIN documents d ON d.customer_id = c.customer_id
        WHERE 1=1
    """
    params = []
    if name:
        query += " AND c.name LIKE ?"
        params.append(f"%{name}%")
    if mobile:
        query += " AND c.mobile LIKE ?"
        params.append(f"%{mobile}%")
    if doc_number:
        query += " AND d.document_number LIKE ?"
        params.append(f"%{doc_number}%")
    if status and status != "All":
        query += " AND fv.verification_status = ?"
        params.append(status)
    if date:
        query += " AND fv.verification_date LIKE ?"
        params.append(f"{date}%")
    query += " ORDER BY fv.verification_date DESC"
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ---------------- DASHBOARD STATS ----------------

def get_dashboard_stats():
    conn = get_connection()
    cur = conn.cursor()

    stats = {}
    cur.execute("SELECT COUNT(*) as cnt FROM customers")
    stats["total_customers"] = cur.fetchone()["cnt"]

    cur.execute("SELECT COUNT(*) as cnt FROM face_verification WHERE verification_status='VERIFIED'")
    stats["approved"] = cur.fetchone()["cnt"]

    cur.execute("SELECT COUNT(*) as cnt FROM face_verification WHERE verification_status='REJECTED'")
    stats["rejected"] = cur.fetchone()["cnt"]

    cur.execute("""
        SELECT COUNT(*) as cnt FROM customers
        WHERE customer_id NOT IN (SELECT customer_id FROM face_verification)
    """)
    stats["pending"] = cur.fetchone()["cnt"]

    today = datetime.now().strftime("%Y-%m-%d")
    cur.execute("SELECT COUNT(*) as cnt FROM customers WHERE created_at LIKE ?", (f"{today}%",))
    stats["today_registrations"] = cur.fetchone()["cnt"]

    cur.execute("SELECT COUNT(*) as cnt FROM face_verification WHERE verification_date LIKE ?", (f"{today}%",))
    stats["today_verifications"] = cur.fetchone()["cnt"]

    cur.execute("""
        SELECT substr(verification_date,1,10) as day, COUNT(*) as cnt
        FROM face_verification GROUP BY day ORDER BY day DESC LIMIT 14
    """)
    stats["daily_kyc"] = [dict(r) for r in cur.fetchall()]

    cur.execute("""
        SELECT substr(verification_date,1,7) as month, COUNT(*) as cnt
        FROM face_verification GROUP BY month ORDER BY month DESC LIMIT 12
    """)
    stats["monthly_kyc"] = [dict(r) for r in cur.fetchall()]

    conn.close()
    return stats
