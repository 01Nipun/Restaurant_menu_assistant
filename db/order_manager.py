"""
Order Manager — Handles user accounts, orders, and loyalty program.
Uses SQLite for persistent storage.
"""

import sqlite3
import json
import uuid
from datetime import datetime
from config import ORDER_DB_PATH, LOYALTY_DISCOUNT_THRESHOLD, LOYALTY_DISCOUNT_PERCENT


class OrderManager:
    def __init__(self):
        self.db_path = ORDER_DB_PATH
        self._init_db()

    def _get_conn(self):
        """Get a new connection each time (thread-safe for Streamlit)."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Create tables if they don't exist."""
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                total_orders INTEGER DEFAULT 0,
                total_spent REAL DEFAULT 0.0,
                is_loyalty_member INTEGER DEFAULT 0,
                created_date TEXT NOT NULL,
                last_order_date TEXT
            )
        """)

        # Create UNIQUE index on username to prevent duplicates
        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_username
            ON users(username COLLATE NOCASE)
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                items TEXT NOT NULL,
                subtotal REAL NOT NULL,
                discount REAL DEFAULT 0.0,
                discount_percent REAL DEFAULT 0.0,
                final_amount REAL NOT NULL,
                special_instructions TEXT,
                status TEXT DEFAULT 'confirmed',
                timestamp TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)

        conn.commit()
        conn.close()

    def get_or_create_user(self, username):
        """
        Look up user by username (case-insensitive).
        If exists → return existing user data.
        If not → create new user and return.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        # Check if username already exists (case-insensitive)
        cursor.execute(
            "SELECT * FROM users WHERE username COLLATE NOCASE = ?",
            (username.strip(),)
        )
        row = cursor.fetchone()

        if row:
            # Existing user found — return their data
            user_data = {
                "user_id": row["user_id"],
                "username": row["username"],
                "total_orders": row["total_orders"],
                "total_spent": round(row["total_spent"], 2),
                "is_loyalty_member": bool(row["is_loyalty_member"]),
                "discount_percent": LOYALTY_DISCOUNT_PERCENT if row["is_loyalty_member"] else 0,
                "created_date": row["created_date"],
                "last_order_date": row["last_order_date"],
                "is_returning": True
            }
            conn.close()
            return user_data

        # New user — create entry
        user_id = str(uuid.uuid4())[:8]
        created_date = datetime.now().isoformat()

        cursor.execute(
            """INSERT INTO users (user_id, username, total_orders, total_spent,
               is_loyalty_member, created_date, last_order_date)
               VALUES (?, ?, 0, 0.0, 0, ?, NULL)""",
            (user_id, username.strip(), created_date)
        )
        conn.commit()
        conn.close()

        return {
            "user_id": user_id,
            "username": username.strip(),
            "total_orders": 0,
            "total_spent": 0.0,
            "is_loyalty_member": False,
            "discount_percent": 0,
            "created_date": created_date,
            "last_order_date": None,
            "is_returning": False
        }

    def place_order(self, user_id, items, special_instructions=""):
        """Place an order and update user stats."""
        conn = self._get_conn()
        cursor = conn.cursor()

        # Calculate subtotal
        subtotal = 0.0
        for item in items:
            qty = item.get("quantity", 1)
            price = float(item.get("price", 0))
            subtotal += qty * price

        subtotal = round(subtotal, 2)

        # Check loyalty status BEFORE this order
        cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        user_row = cursor.fetchone()

        discount = 0.0
        discount_percent = 0.0

        if user_row and user_row["is_loyalty_member"]:
            discount_percent = LOYALTY_DISCOUNT_PERCENT
            discount = round(subtotal * (discount_percent / 100), 2)

        final_amount = round(subtotal - discount, 2)

        # Generate order ID
        order_id = f"ORD-{str(uuid.uuid4())[:6].upper()}"
        timestamp = datetime.now().isoformat()

        # Insert order
        items_json = json.dumps(items)
        cursor.execute(
            """INSERT INTO orders (order_id, user_id, items, subtotal, discount,
               discount_percent, final_amount, special_instructions, status, timestamp)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'confirmed', ?)""",
            (order_id, user_id, items_json, subtotal, discount,
             discount_percent, final_amount, special_instructions, timestamp)
        )

        # Update user stats
        new_total_orders = (user_row["total_orders"] + 1) if user_row else 1
        new_total_spent = round((user_row["total_spent"] + final_amount) if user_row else final_amount, 2)
        new_loyalty = 1 if new_total_orders >= LOYALTY_DISCOUNT_THRESHOLD else 0

        cursor.execute(
            """UPDATE users
               SET total_orders = ?,
                   total_spent = ?,
                   is_loyalty_member = ?,
                   last_order_date = ?
               WHERE user_id = ?""",
            (new_total_orders, new_total_spent, new_loyalty, timestamp, user_id)
        )

        conn.commit()
        conn.close()

        return {
            "order_id": order_id,
            "user_id": user_id,
            "items": items,
            "subtotal": subtotal,
            "discount": discount,
            "discount_percent": discount_percent,
            "final_amount": final_amount,
            "special_instructions": special_instructions,
            "status": "confirmed",
            "timestamp": timestamp
        }

    def get_user_stats(self, user_id):
        """Get user statistics."""
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return {
            "user_id": row["user_id"],
            "username": row["username"],
            "total_orders": row["total_orders"],
            "total_spent": round(row["total_spent"], 2),
            "is_loyalty_member": bool(row["is_loyalty_member"]),
            "discount_percent": LOYALTY_DISCOUNT_PERCENT if row["is_loyalty_member"] else 0,
            "created_date": row["created_date"],
            "last_order_date": row["last_order_date"],
            "is_returning": True
        }

    def get_order_history(self, user_id, limit=10):
        """Get order history for a user."""
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute(
            """SELECT * FROM orders
               WHERE user_id = ?
               ORDER BY timestamp DESC
               LIMIT ?""",
            (user_id, limit)
        )
        rows = cursor.fetchall()
        conn.close()

        orders = []
        for row in rows:
            try:
                items_list = json.loads(row["items"])
                item_names = []
                for item in items_list:
                    if isinstance(item, dict):
                        item_names.append(item.get("dish_name", "Unknown"))
                    else:
                        item_names.append(str(item))
            except (json.JSONDecodeError, TypeError):
                item_names = ["Unknown"]

            orders.append({
                "order_id": row["order_id"],
                "items": item_names,
                "subtotal": round(row["subtotal"], 2),
                "discount": round(row["discount"], 2),
                "final_amount": round(row["final_amount"], 2),
                "status": row["status"],
                "date": row["timestamp"]
            })

        return orders