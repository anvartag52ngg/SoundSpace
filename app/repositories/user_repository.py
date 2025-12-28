# app/repositories/user_repository.py
from .database import Database
from app.models.user import User


class UserRepository:
    def __init__(self):
        self.db = Database()

    def find_by_username(self, username):
        """Найти пользователя по имени"""
        query = "SELECT * FROM users WHERE username = ?"
        result = self.db.execute_query(query, (username,))

        if result:
            # result[0] это sqlite3.Row
            row = result[0]
            return User(
                id=row['id'],
                username=row['username'],
                email=row['email'],
                password_hash=row['password_hash'],
            )
        return None

    def find_by_email(self, email):
        """Найти пользователя по email"""
        query = "SELECT * FROM users WHERE email = ?"
        result = self.db.execute_query(query, (email,))

        if result:
            row = result[0]
            return User(
                id=row['id'],
                username=row['username'],
                email=row['email'],
                password_hash=row['password_hash'],
            )
        return None

    def create(self, user):
        """Создать нового пользователя"""
        query = """
        INSERT INTO users (username, email, password_hash, bio)
        VALUES (?, ?, ?, ?)
        """

        # Получаем connection для текущего потока
        conn = self.db.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(query, (
                user.username,
                user.email,
                user.password_hash,
                user.bio or ''
            ))
            conn.commit()

            # Получаем ID вставленной записи
            user.id = cursor.lastrowid
            return user

        except Exception as e:
            conn.rollback()
            raise e

    def find_by_id(self, user_id):
        """Найти пользователя по ID"""
        query = "SELECT * FROM users WHERE id = ?"
        result = self.db.execute_query(query, (user_id,))

        if result:
            row = result[0]
            return User(
                id=row['id'],
                username=row['username'],
                email=row['email'],
                password_hash=row['password_hash'],
            )
        return None