import aiosqlite
import os

DB_PATH = "kopir.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # Foydalanuvchilar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                telegram_id INTEGER UNIQUE,
                username TEXT,
                full_name TEXT,
                language TEXT DEFAULT 'uz',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Kategoriyalar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name_uz TEXT NOT NULL,
                name_ru TEXT NOT NULL,
                is_active INTEGER DEFAULT 1
            )
        """)

        # Taomlar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER,
                name_uz TEXT NOT NULL,
                name_ru TEXT NOT NULL,
                description_uz TEXT,
                description_ru TEXT,
                price INTEGER NOT NULL,
                photo_id TEXT,
                is_available INTEGER DEFAULT 1,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """)

        # Buyurtmalar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                order_type TEXT,
                phone TEXT,
                location_lat REAL,
                location_lon REAL,
                total_price INTEGER,
                status TEXT DEFAULT 'pending',
                receipt_photo TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(telegram_id)
            )
        """)

        # Buyurtma tafsilotlari
        await db.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER,
                product_id INTEGER,
                product_name TEXT,
                quantity INTEGER,
                price INTEGER,
                FOREIGN KEY (order_id) REFERENCES orders(id)
            )
        """)

        # Stollar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS tables (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_number INTEGER UNIQUE,
                capacity INTEGER,
                is_active INTEGER DEFAULT 1
            )
        """)

        # Bronlar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                table_id INTEGER,
                phone TEXT,
                guests INTEGER,
                date TEXT,
                time TEXT,
                total_price INTEGER DEFAULT 0,
                payment_percent INTEGER DEFAULT 100,
                payment_amount INTEGER DEFAULT 0,
                status TEXT DEFAULT 'pending',
                receipt_photo TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(telegram_id),
                FOREIGN KEY (table_id) REFERENCES tables(id)
            )
        """)

        # Bron buyurtma tafsilotlari
        await db.execute("""
            CREATE TABLE IF NOT EXISTS reservation_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reservation_id INTEGER,
                product_id INTEGER,
                product_name TEXT,
                quantity INTEGER,
                price INTEGER,
                FOREIGN KEY (reservation_id) REFERENCES reservations(id)
            )
        """)

        # Sozlamalar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)

        # Default sozlamalar
        await db.execute("""
            INSERT OR IGNORE INTO settings (key, value) VALUES
            ('card_number', '0000 0000 0000 0000'),
            ('card_owner', 'Karta Egasi')
        """)

        await db.commit()

# ===== FOYDALANUVCHI =====
async def get_user(telegram_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE telegram_id=?", (telegram_id,)) as cursor:
            return await cursor.fetchone()

async def add_user(telegram_id, username, full_name, language='uz'):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT OR IGNORE INTO users (telegram_id, username, full_name, language)
            VALUES (?, ?, ?, ?)
        """, (telegram_id, username, full_name, language))
        await db.commit()

async def update_user_language(telegram_id, language):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET language=? WHERE telegram_id=?", (language, telegram_id))
        await db.commit()

async def get_user_language(telegram_id):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT language FROM users WHERE telegram_id=?", (telegram_id,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 'uz'

# ===== KATEGORIYALAR =====
async def get_categories():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM categories WHERE is_active=1") as cursor:
            return await cursor.fetchall()

async def get_all_categories():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM categories") as cursor:
            return await cursor.fetchall()

async def add_category(name_uz, name_ru):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO categories (name_uz, name_ru) VALUES (?, ?)", (name_uz, name_ru))
        await db.commit()

async def delete_category(category_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM categories WHERE id=?", (category_id,))
        await db.commit()

# ===== TAOMLAR =====
async def get_products(category_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM products WHERE category_id=? AND is_available=1", (category_id,)) as cursor:
            return await cursor.fetchall()

async def get_all_products():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT p.*, c.name_uz as cat_name FROM products p JOIN categories c ON p.category_id=c.id") as cursor:
            return await cursor.fetchall()

async def get_product(product_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM products WHERE id=?", (product_id,)) as cursor:
            return await cursor.fetchone()

async def add_product(category_id, name_uz, name_ru, desc_uz, desc_ru, price, photo_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO products (category_id, name_uz, name_ru, description_uz, description_ru, price, photo_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (category_id, name_uz, name_ru, desc_uz, desc_ru, price, photo_id))
        await db.commit()

async def delete_product(product_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM products WHERE id=?", (product_id,))
        await db.commit()

async def toggle_product(product_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE products SET is_available = CASE WHEN is_available=1 THEN 0 ELSE 1 END WHERE id=?", (product_id,))
        await db.commit()

# ===== STOLLAR =====
async def get_tables():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM tables WHERE is_active=1 ORDER BY table_number") as cursor:
            return await cursor.fetchall()

async def add_table(table_number, capacity):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO tables (table_number, capacity) VALUES (?, ?)", (table_number, capacity))
        await db.commit()

async def delete_table(table_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM tables WHERE id=?", (table_id,))
        await db.commit()

async def get_table(table_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM tables WHERE id=?", (table_id,)) as cursor:
            return await cursor.fetchone()

# ===== BUYURTMALAR =====
async def create_order(user_id, order_type, phone, lat, lon, total_price):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            INSERT INTO orders (user_id, order_type, phone, location_lat, location_lon, total_price)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, order_type, phone, lat, lon, total_price))
        await db.commit()
        return cursor.lastrowid

async def add_order_items(order_id, items):
    async with aiosqlite.connect(DB_PATH) as db:
        for item in items:
            await db.execute("""
                INSERT INTO order_items (order_id, product_id, product_name, quantity, price)
                VALUES (?, ?, ?, ?, ?)
            """, (order_id, item['id'], item['name'], item['qty'], item['price']))
        await db.commit()

async def update_order_receipt(order_id, photo_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE orders SET receipt_photo=? WHERE id=?", (photo_id, order_id))
        await db.commit()

async def update_order_status(order_id, status):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
        await db.commit()

async def get_order(order_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM orders WHERE id=?", (order_id,)) as cursor:
            return await cursor.fetchone()

async def get_order_items(order_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM order_items WHERE order_id=?", (order_id,)) as cursor:
            return await cursor.fetchall()

async def get_user_orders(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM orders WHERE user_id=? ORDER BY created_at DESC LIMIT 10", (user_id,)) as cursor:
            return await cursor.fetchall()

# ===== BRONLAR =====
async def create_reservation(user_id, table_id, phone, guests, date, time, total_price, payment_percent, payment_amount):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            INSERT INTO reservations (user_id, table_id, phone, guests, date, time, total_price, payment_percent, payment_amount)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, table_id, phone, guests, date, time, total_price, payment_percent, payment_amount))
        await db.commit()
        return cursor.lastrowid

async def add_reservation_items(reservation_id, items):
    async with aiosqlite.connect(DB_PATH) as db:
        for item in items:
            await db.execute("""
                INSERT INTO reservation_items (reservation_id, product_id, product_name, quantity, price)
                VALUES (?, ?, ?, ?, ?)
            """, (reservation_id, item['id'], item['name'], item['qty'], item['price']))
        await db.commit()

async def update_reservation_receipt(reservation_id, photo_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE reservations SET receipt_photo=? WHERE id=?", (photo_id, reservation_id))
        await db.commit()

async def update_reservation_status(reservation_id, status):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE reservations SET status=? WHERE id=?", (status, reservation_id))
        await db.commit()

async def get_reservation(reservation_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM reservations WHERE id=?", (reservation_id,)) as cursor:
            return await cursor.fetchone()

async def get_reservation_items(reservation_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM reservation_items WHERE reservation_id=?", (reservation_id,)) as cursor:
            return await cursor.fetchall()

async def get_user_reservations(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM reservations WHERE user_id=? ORDER BY created_at DESC LIMIT 10", (user_id,)) as cursor:
            return await cursor.fetchall()

# ===== SOZLAMALAR =====
async def get_setting(key):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT value FROM settings WHERE key=?", (key,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None

async def set_setting(key, value):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
        await db.commit()
