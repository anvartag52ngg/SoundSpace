import os
import uuid
from werkzeug.utils import secure_filename
from flask import Blueprint, request, render_template, redirect, url_for, flash, \
    session, current_app

audio_bp = Blueprint('audio', __name__, url_prefix='/audio')

from app.repositories.database import Database
from app.repositories.audio_repository import AudioRepository

db = Database()
audio_repo = AudioRepository(db)


# Простые фильтры
@audio_bp.app_template_filter('datetimeformat')
def datetimeformat(value):
    return str(value)[:19]


@audio_bp.app_template_filter('truncate')
def truncate_filter(s, length=100):
    return s[:length] + '...' if len(s) > length else s


@audio_bp.app_template_filter('format_duration')
def format_duration_filter(seconds):
    """Форматирует секунды в MM:SS"""
    if not seconds:
        return "0:00"

    minutes = seconds // 60
    remaining_seconds = seconds % 60
    return f"{minutes}:{remaining_seconds:02d}"

# Маршруты
@audio_bp.route('/')
def list():
    """Список всех аудиозаписей"""
    audios = audio_repo.get_all()
    return render_template('audio/list.html', audios=audios)


@audio_bp.route('/<int:audio_id>')
def detail(audio_id):
    """Детальная страница аудиозаписи"""
    audio = audio_repo.get_by_id(audio_id)
    if not audio:
        flash('Аудиозапись не найдена', 'danger')
        return redirect(url_for('audio.list'))

    # Просто вызываем, не проверяем ошибки
    audio_repo.increment_play_count(audio_id)

    return render_template('audio/detail.html', audio=audio)


@audio_bp.route('/upload', methods=['GET', 'POST'])
def upload():
    """Загрузка новой аудиозаписи"""
    if 'user_id' not in session:
        flash('Войдите в систему', 'warning')
        return redirect(url_for('auth.login'))

    if request.method == 'GET':
        return render_template('audio/upload.html')

    # Получение данных формы
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()

    # Получение файла
    audio_file = request.files.get('audio_file')

    # Валидация
    if not title:
        flash('Введите название', 'danger')
        return render_template('audio/upload.html')

    if not audio_file or audio_file.filename == '':
        flash('Выберите аудиофайл', 'danger')
        return render_template('audio/upload.html')

    # Проверка расширения файла
    allowed_extensions = {'mp3', 'wav', 'ogg', 'm4a', 'flac'}
    filename = secure_filename(audio_file.filename)
    file_ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''

    if file_ext not in allowed_extensions:
        flash('Разрешены только файлы: MP3, WAV, OGG, M4A, FLAC', 'danger')
        return render_template('audio/upload.html')

    # Сохранение файла
    upload_folder = os.path.join(current_app.root_path, 'static', 'audio')
    os.makedirs(upload_folder, exist_ok=True)

    unique_filename = f"{uuid.uuid4().hex}_{filename}"
    filepath = os.path.join(upload_folder, unique_filename)

    try:
        audio_file.save(filepath)

        # Определение продолжительности файла
        duration = 180  # значение по умолчанию
        try:
            from mutagen import File
            audio_info = File(filepath)
            if audio_info:
                duration = int(audio_info.info.length)
        except:
            pass  # Оставляем значение по умолчанию, если не удалось определить

        # Определение размера файла
        file_size = os.path.getsize(filepath)

        # Создание записи в БД
        audio_data = {
            'title': title,
            'description': description,
            'filename': unique_filename,
            'file_url': f'/static/audio/{unique_filename}',
            'user_id': session['user_id'],
            'duration': duration,
            'file_size': file_size,
            'is_public': 1
        }

        audio_id = audio_repo.create(audio_data)

        if audio_id:
            flash('Аудиозапись успешно загружена!', 'success')
            return redirect(url_for('audio.detail', audio_id=audio_id))
        else:
            flash('Ошибка при сохранении в базу данных', 'danger')

    except Exception as e:
        flash(f'Ошибка при загрузке файла: {str(e)}', 'danger')

    return render_template('audio/upload.html')


@audio_bp.route('/<int:audio_id>/edit', methods=['GET', 'POST'])
def edit(audio_id):
    """Редактирование аудиозаписи"""
    audio = audio_repo.get_by_id(audio_id)

    if not audio:
        flash('Запись не найдена', 'danger')
        return redirect(url_for('audio.list'))

    if 'user_id' not in session or session['user_id'] != audio['user_id']:
        flash('Нет прав', 'danger')
        return redirect(url_for('audio.detail', audio_id=audio_id))

    if request.method == 'GET':
        return render_template('audio/edit.html', audio=audio)

    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()

    if not title:
        flash('Введите название', 'danger')
        return render_template('audio/edit.html', audio=audio)

    updated = audio_repo.update(audio_id, {
        'title': title,
        'description': description
    })

    if updated:
        flash('Обновлено!', 'success')
        return redirect(url_for('audio.detail', audio_id=audio_id))

    flash('Ошибка', 'danger')
    return render_template('audio/edit.html', audio=audio)


@audio_bp.route('/<int:audio_id>/delete', methods=['POST'])
def delete(audio_id):
    """Удаление аудиозаписи"""
    audio = audio_repo.get_by_id(audio_id)

    if not audio:
        flash('Запись не найдена', 'danger')
        return redirect(url_for('audio.list'))

    if 'user_id' not in session or session['user_id'] != audio['user_id']:
        flash('Нет прав', 'danger')
        return redirect(url_for('audio.detail', audio_id=audio_id))

    deleted = audio_repo.delete(audio_id)

    if deleted:
        flash('Удалено!', 'success')
    else:
        flash('Ошибка', 'danger')

    return redirect(url_for('audio.list'))