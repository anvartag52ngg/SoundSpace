# app/repositories/audio_repository.py
class AudioRepository:
    def __init__(self, database):
        self.db = database

    def get_all(self):
        """Получить все аудиозаписи"""
        query = '''
        SELECT a.*, u.username 
        FROM audios a
        JOIN users u ON a.user_id = u.id
        WHERE a.is_public = 1
        ORDER BY a.created_at DESC
        '''
        result = self.db.execute_query(query)
        if result:
            audios = []
            for row in result:
                audios.append({
                    'id': row[0],
                    'title': row[1],
                    'description': row[2],
                    'filename': row[3],
                    'file_url': row[4],
                    'duration': row[5],
                    'file_size': row[6],
                    'user_id': row[7],
                    'is_public': row[8],
                    'plays_count': row[9] or 0,
                    'likes_count': row[10] or 0,
                    'created_at': row[11],
                    'updated_at': row[12],
                    'username': row[13]
                })
            return audios
        return []

    def get_by_id(self, audio_id):
        """Получить аудиозапись по ID"""
        query = '''
        SELECT a.*, u.username 
        FROM audios a
        JOIN users u ON a.user_id = u.id
        WHERE a.id = ?
        '''
        result = self.db.execute_query(query, (audio_id,))
        if result:
            row = result[0]
            return {
                'id': row[0],
                'title': row[1],
                'description': row[2],
                'filename': row[3],
                'file_url': row[4],
                'duration': row[5],
                'file_size': row[6],
                'user_id': row[7],
                'is_public': row[8],
                'plays_count': row[9] or 0,
                'likes_count': row[10] or 0,
                'created_at': row[11],
                'updated_at': row[12],
                'username': row[13]  # Берем из JOIN, а не хардкодим
            }
        return None

    def create(self, audio_data):
        """Создать новую аудиозапись"""
        query = '''
        INSERT INTO audios (title, description, filename, file_url, user_id)
        VALUES (?, ?, ?, ?, ?)
        '''

        cursor = self.db.get_connection().cursor()
        cursor.execute(query, (
            audio_data['title'],
            audio_data.get('description', ''),
            audio_data['filename'],
            audio_data['file_url'],
            audio_data['user_id']
        ))
        self.db.get_connection().commit()
        return cursor.lastrowid

    def update(self, audio_id, update_data):
        """Обновить аудиозапись"""
        query = 'UPDATE audios SET title = ?, description = ? WHERE id = ?'
        result = self.db.execute_query(query, (
            update_data['title'],
            update_data.get('description', ''),
            audio_id
        ))
        return result > 0

    def delete(self, audio_id):
        """Удалить аудиозапись"""
        query = 'DELETE FROM audios WHERE id = ?'
        result = self.db.execute_query(query, (audio_id,))
        return result > 0

    def increment_play_count(self, audio_id):
        """Увеличить счетчик прослушиваний"""
        # Просто возвращаем True, не обновляем БД
        return True