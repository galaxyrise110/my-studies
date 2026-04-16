import sqlite3
import hashlib
from datetime import datetime

def init_db():
    """Создает все таблицы и добавляет администратора"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Таблица писателей 
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS writers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            birth_year INTEGER,
            death_year INTEGER,
            biography TEXT,
            portrait_path TEXT
        )
    ''')

    # Таблица произведений
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            writer_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            year INTEGER,
            genre TEXT,
            FOREIGN KEY (writer_id) REFERENCES writers (id) ON DELETE CASCADE
        )
    ''')

    # Таблица пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            last_password_change TEXT
        )
    ''')

    # Создаем администратора если нет
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        password_hash = hashlib.sha256("admin123".encode()).hexdigest()
        cursor.execute('''
            INSERT INTO users (username, password_hash, last_password_change)
            VALUES (?, ?, ?)
        ''', ('admin', password_hash, datetime.now().strftime('%Y-%m-%d')))

    conn.commit()
    conn.close()

def get_connection():
    return sqlite3.connect('database.db')

# ============ ПИСАТЕЛИ ============
def get_all_writers():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, full_name, birth_year, death_year FROM writers ORDER BY full_name')
    writers = cursor.fetchall()
    conn.close()
    return writers

def get_writer_by_id(writer_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, full_name, birth_year, death_year, biography, portrait_path FROM writers WHERE id = ?', (writer_id,))
    writer = cursor.fetchone()
    conn.close()
    return writer

def add_writer(full_name, birth_year, death_year, biography, portrait_path):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO writers (full_name, birth_year, death_year, biography, portrait_path)
        VALUES (?, ?, ?, ?, ?)
    ''', (full_name, birth_year, death_year, biography, portrait_path))
    writer_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return writer_id

def update_writer(writer_id, full_name, birth_year, death_year, biography, portrait_path):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE writers SET full_name = ?, birth_year = ?, death_year = ?, biography = ?, portrait_path = ?
        WHERE id = ?
    ''', (full_name, birth_year, death_year, biography, portrait_path, writer_id))
    conn.commit()
    conn.close()

def delete_writer(writer_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM writers WHERE id = ?', (writer_id,))
    conn.commit()
    conn.close()

# ============ ПРОИЗВЕДЕНИЯ ============
def get_books_by_writer(writer_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, title, year, genre FROM books WHERE writer_id = ? ORDER BY year', (writer_id,))
    books = cursor.fetchall()
    conn.close()
    return books

def get_books_by_title(title):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT books.title, books.year, writers.full_name, books.genre
        FROM books JOIN writers ON books.writer_id = writers.id
        WHERE books.title LIKE ?
        ORDER BY books.title
    ''', (f'%{title}%',))
    books = cursor.fetchall()
    conn.close()
    return books

def get_books_by_genre(genre):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT books.title, books.year, writers.full_name, books.genre
        FROM books JOIN writers ON books.writer_id = writers.id
        WHERE books.genre LIKE ?
        ORDER BY books.title
    ''', (f'%{genre}%',))
    books = cursor.fetchall()
    conn.close()
    return books

def add_book(writer_id, title, year, genre):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO books (writer_id, title, year, genre) VALUES (?, ?, ?, ?)',
                   (writer_id, title, year, genre))
    conn.commit()
    conn.close()

def update_book(book_id, title, year, genre):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE books SET title = ?, year = ?, genre = ? WHERE id = ?',
                   (title, year, genre, book_id))
    conn.commit()
    conn.close()

def delete_book(book_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM books WHERE id = ?', (book_id,))
    conn.commit()
    conn.close()

def search_writers_by_filters(title_filter, genre_filter):
    conn = get_connection()
    cursor = conn.cursor()
    query = '''
        SELECT DISTINCT w.id, w.full_name, w.birth_year, w.death_year
        FROM writers w
        LEFT JOIN books b ON w.id = b.writer_id
        WHERE 1=1
    '''
    params = []

    if title_filter:
        query += " AND b.title LIKE ?"
        params.append(f'%{title_filter}%')

    if genre_filter:
        query += " AND b.genre LIKE ?"
        params.append(f'%{genre_filter}%')

    query += " ORDER BY w.full_name"

    cursor.execute(query, params)
    writers = cursor.fetchall()
    conn.close()
    return writers

# ============ ПОЛЬЗОВАТЕЛИ ============
def get_user_by_username(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT username, password_hash, last_password_change FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()
    return user

def update_user_password(username, password_hash, new_date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET password_hash = ?, last_password_change = ? WHERE username = ?",
                   (password_hash, new_date, username))
    conn.commit()
    conn.close()
