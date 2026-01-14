import sqlite3
import os
import hashlib
import secrets
from datetime import datetime, timedelta
from cryptography.fernet import Fernet

DB_FOLDER = "data"
DB_PATH = os.path.join(DB_FOLDER, "budget.db")
ENCRYPTION_KEY = os.environ.get("ENCRYPTION_KEY", "default-key-change-in-production").encode()


def get_connection():
    if not os.path.exists(DB_FOLDER):
        os.makedirs(DB_FOLDER)
    conn = sqlite3.connect(DB_PATH)
    return conn


def hash_pin(pin: str) -> str:
    """Hash safety PIN using SHA-256"""
    return hashlib.sha256(pin.encode()).hexdigest()


def encrypt_credentials(data: str) -> str:
    """Encrypt sensitive bank credentials"""
    try:
        cipher = Fernet(Fernet.generate_key())
        return cipher.encrypt(data.encode()).decode()
    except:
        # Fallback if encryption key generation fails
        return data


def decrypt_credentials(encrypted_data: str) -> str:
    """Decrypt sensitive bank credentials"""
    try:
        cipher = Fernet(ENCRYPTION_KEY)
        return cipher.decrypt(encrypted_data.encode()).decode()
    except:
        # Fallback if decryption fails
        return encrypted_data


def generate_verification_code() -> str:
    """Generate a 6-digit verification code"""
    return ''.join([str(secrets.randbelow(10)) for _ in range(6)])


def create_user_simple(name: str, pin: str) -> dict:
    """Create a new user with name and PIN, and auto-create default categories"""
    # Validate inputs
    if not name or not name.strip():
        return {"success": False, "error": "Name cannot be empty"}
    
    if not pin or not pin.isdigit() or len(pin) != 4:
        return {"success": False, "error": "PIN must be exactly 4 digits"}
    
    name = name.strip()
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if name already exists
        cursor.execute("SELECT id FROM users WHERE name = ?", (name,))
        if cursor.fetchone():
            conn.close()
            return {"success": False, "error": f"Name '{name}' is already taken"}
        
        # Hash and insert
        hashed_pin = hash_pin(pin)
        cursor.execute("""
            INSERT INTO users (name, safety_pin)
            VALUES (?, ?)
        """, (name, hashed_pin))
        
        conn.commit()
        user_id = cursor.lastrowid
        
        # Auto-create default spending categories for new user
        default_categories = [
            ("Food", 50000),
            ("Transport", 30000),
            ("Entertainment", 20000),
            ("Utilities", 40000),
            ("Healthcare", 25000),
            ("Shopping", 35000),
            ("Savings", 100000)
        ]
        
        for category_name, monthly_limit in default_categories:
            cursor.execute("""
                INSERT INTO categories (user_id, name, monthly_limit)
                VALUES (?, ?, ?)
            """, (user_id, category_name, monthly_limit))
        
        conn.commit()
        conn.close()
        
        print(f"User created: id={user_id}, name={name}")
        print(f"Auto-created {len(default_categories)} default categories for user {user_id}")
        
        return {
            "success": True,
            "user_id": user_id,
            "message": "Account created successfully with default spending categories"
        }
    except sqlite3.IntegrityError as e:
        if "UNIQUE constraint failed" in str(e):
            return {"success": False, "error": f"Name '{name}' is already taken"}
        return {"success": False, "error": f"Database error: {str(e)}"}
    except Exception as e:
        print(f"Exception in create_user_simple: {str(e)}")
        return {"success": False, "error": f"Error: {str(e)}"}


def verify_pin(user_id: int, pin: str) -> bool:
    """Verify user PIN for login"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT safety_pin FROM users WHERE id = ?", (user_id,))
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            return False
        
        hashed_pin = hash_pin(pin)
        return result[0] == hashed_pin
    except:
        conn.close()
        return False


def get_user_by_name(name: str) -> dict:
    """Get user by name"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, name FROM users WHERE name = ?", (name,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return {"id": result[0], "name": result[1]}
    return None


def get_user_by_id(user_id: int) -> dict:
    """Get user by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, name FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {"id": row[0], "name": row[1]}
    return None


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            safety_pin TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount REAL,
            category TEXT,
            description TEXT,
            date TEXT,
            source TEXT DEFAULT 'manual',
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS income (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount REAL,
            source TEXT,
            date TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT,
            monthly_limit REAL,
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(user_id, name)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            description TEXT,
            event_type TEXT,
            start_date TEXT,
            end_date TEXT,
            estimated_cost REAL DEFAULT 0,
            category TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bank_integrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            bank_name TEXT,
            account_type TEXT,
            encrypted_credentials TEXT,
            last_sync TIMESTAMP,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS forecasts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            forecast_type TEXT,
            forecast_days INTEGER,
            category TEXT,
            predicted_amount REAL,
            confidence_score REAL,
            generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ai_recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            recommendation_type TEXT,
            title TEXT,
            description TEXT,
            priority TEXT,
            based_on TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            dismissed BOOLEAN DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()

