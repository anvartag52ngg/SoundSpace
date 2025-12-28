# test_db.py
import sqlite3

conn = sqlite3.connect('app.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Проверьте пользователей
print("=== ПОЛЬЗОВАТЕЛИ ===")
cursor.execute("SELECT id, username FROM users")
for row in cursor.fetchall():
    print(f"ID: {row['id']}, Username: {row['username']}")

print("\n=== АУДИОЗАПИСИ С ПОЛЬЗОВАТЕЛЯМИ ===")
cursor.execute('''
    SELECT a.id, a.title, a.user_id, u.username 
    FROM audios a 
    LEFT JOIN users u ON a.user_id = u.id
''')
for row in cursor.fetchall():
    print(f"Audio: '{row['title']}' | User ID: {row['user_id']} | Username: {row['username']}")

conn.close()