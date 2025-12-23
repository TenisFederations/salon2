import sqlite3

DB_NAME = "salon.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Таблица пользователей
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT
    )
    """)

    # Таблица услуг
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS services(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        category TEXT,
        price REAL
    )
    """)

    # Таблица записей
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS appointments(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        service_id INTEGER,
        date TEXT,
        hour INTEGER,
        status TEXT DEFAULT 'Ожидание',
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(service_id) REFERENCES services(id)
    )
    """)

    # Добавим тестовых пользователей (если еще нет)
    users = fetch_query("SELECT * FROM users")
    if not users:
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("admin", "admin123", "admin"))
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("master1", "master123", "employee"))
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("client1", "client123", "client"))

    # Добавим тестовые услуги (если еще нет)
    services = fetch_query("SELECT * FROM services")
    if not services:
        cursor.execute("INSERT INTO services (name, category, price) VALUES (?, ?, ?)", ("Стрижка", "Волосы", 500))
        cursor.execute("INSERT INTO services (name, category, price) VALUES (?, ?, ?)", ("Маникюр", "Ногти", 700))
        cursor.execute("INSERT INTO services (name, category, price) VALUES (?, ?, ?)", ("Макияж", "Косметика", 1000))

    conn.commit()
    conn.close()


def fetch_query(query, params=()):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(query, params)
    result = cursor.fetchall()
    conn.close()
    return result

def execute_query(query, params=()):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(query, params)
    conn.commit()
    conn.close()

# Инициализация базы при запуске
if __name__ == "__main__":
    init_db()
    print("База данных и тестовые профили созданы!")
