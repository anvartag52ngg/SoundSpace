# app/repositories/database.py
import os
import sqlite3
import threading
from dotenv import load_dotenv

load_dotenv()


class Database:
    # Используем threading.local() для хранения соединения в каждом потоке
    _local = threading.local()
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _get_connection_for_thread(self):
        """Получить соединение для текущего потока"""
        thread_id = threading.get_ident()

        if not hasattr(self._local, 'connection'):
            # Создаем новое соединение для этого потока
            db_url = os.getenv('DATABASE_URL', 'sqlite:///app.db')

            if db_url.startswith('sqlite:///'):
                db_path = db_url.replace('sqlite:///', '')
                os.makedirs(os.path.dirname(db_path) or '.', exist_ok=True)

                conn = sqlite3.connect(db_path, check_same_thread=False)
                conn.row_factory = sqlite3.Row
                conn.execute("PRAGMA foreign_keys = ON")

                self._local.connection = conn
                self._local.thread_id = thread_id

                print(f"Создано подключение SQLite для потока {thread_id}")

                self._create_tables(conn)
            else:
                raise ValueError(f"Неподдерживаемый URL БД: {db_url}")

        return self._local.connection

    def get_connection(self):
        return self._get_connection_for_thread()

    def _create_tables(self, connection):
        cursor = connection.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                bio TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                filename TEXT NOT NULL,
                file_url TEXT NOT NULL,
                duration INTEGER,
                file_size INTEGER,
                user_id INTEGER NOT NULL,
                is_public BOOLEAN DEFAULT 1,
                plays_count INTEGER DEFAULT 0,
                likes_count INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                color TEXT DEFAULT '#6c757d',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audio_tags (
                audio_id INTEGER NOT NULL,
                tag_id INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (audio_id, tag_id),
                FOREIGN KEY (audio_id) REFERENCES audios(id) ON DELETE CASCADE,
                FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                audio_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (audio_id) REFERENCES audios(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        connection.commit()
        print("Таблицы созданы/проверены")

    def execute_query(self, query, params=None):
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)

            if query.strip().upper().startswith('SELECT'):
                result = cursor.fetchall()
                return result

            conn.commit()
            return cursor.rowcount

        except Exception as e:
            conn.rollback()
            print(f"Ошибка SQL: {e}, Запрос: {query}, Параметры: {params}")
            raise e

    def close_all_connections(self):
        if hasattr(self._local, 'connection'):
            self._local.connection.close()
            del self._local.connection
            print("🔒 Все соединения SQLite закрыты")