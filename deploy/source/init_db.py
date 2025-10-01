import sqlite3
import hashlib

def init_database():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    
    # Таблица пенсионных услуг
    cur.execute('''CREATE TABLE IF NOT EXISTS pension_services (
        code TEXT NOT NULL,
        name TEXT NOT NULL
    )''')
    
    # Таблица флага
    cur.execute('''CREATE TABLE IF NOT EXISTS flag (
        flag TEXT NOT NULL
    )''')
    
    # Таблица пользователей
    cur.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT DEFAULT 'user'
    )''')
    
    # Флаг
    flag = 'vka{pensiya_founded}'
    cur.execute("INSERT OR IGNORE INTO flag VALUES (?)", (flag,))
    
    # Пенсионные услуги
    pension_services = [
        ('ПЕН-001', 'Призначення пенсії за віком'),
        ('ПЕН-002', 'Призначення пенсії за інвалідністю'),
        ('ДОВ-045', 'Видача довідки про розмір пенсії'),
        ('vka', 'vka{pensia_founded}'),
    ]
    cur.executemany("INSERT OR IGNORE INTO pension_services VALUES (?, ?)", pension_services)
    
    # Пользователи
    admin_password = hashlib.sha256('admin123'.encode()).hexdigest()
    user_password = hashlib.sha256('password123'.encode()).hexdigest()
    
    users = [
        ('admin', admin_password, 'Адміністратор', 'admin'),
        ('user1', user_password, 'Тестовий Користувач', 'user')
    ]
    
    cur.executemany("INSERT OR IGNORE INTO users (username, password, full_name, role) VALUES (?, ?, ?, ?)", users)
    
    conn.commit()
    conn.close()


if __name__ == '__main__':
    init_database()