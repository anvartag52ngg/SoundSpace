# app/controllers/auth_controller.py
from flask import Blueprint, request, render_template, redirect, url_for, \
    session, flash
from app.repositories.user_repository import UserRepository
from app.models.user import User
from app.utils.password import hash_password, verify_password

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
user_repo = UserRepository()


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('auth/register.html')

    # Обработка POST запроса
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    confirm_password = request.form.get('confirm_password')

    # Валидация
    errors = []
    if not username or len(username) < 3:
        errors.append('Имя пользователя должно быть не менее 3 символов')
    if not email or '@' not in email:
        errors.append('Некорректный email')
    if not password or len(password) < 6:
        errors.append('Пароль должен быть не менее 6 символов')
    if password != confirm_password:
        errors.append('Пароли не совпадают')

    # Проверка существования пользователя
    if user_repo.find_by_username(username):
        errors.append('Пользователь с таким именем уже существует')
    if user_repo.find_by_email(email):
        errors.append('Пользователь с таким email уже существует')

    if errors:
        for error in errors:
            flash(error, 'danger')
        return render_template('auth/register.html')

    # Создание пользователя
    user = User(
        username=username,
        email=email,
        password_hash=hash_password(password),
    )

    created_user = user_repo.create(user)

    if created_user:
        # Автоматический вход после регистрации
        session['user_id'] = created_user.id
        session['username'] = created_user.username
        flash('Регистрация прошла успешно!', 'success')
        return redirect(url_for('home'))

    flash('Ошибка при регистрации', 'danger')
    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('auth/login.html')

    username_or_email = request.form.get('username')
    password = request.form.get('password')

    # Поиск пользователя
    user = user_repo.find_by_username(username_or_email)
    if not user:
        user = user_repo.find_by_email(username_or_email)

    if user and verify_password(user.password_hash, password):
        session['user_id'] = user.id
        session['username'] = user.username
        flash('Вход выполнен успешно!', 'success')
        return redirect(url_for('home'))

    flash('Неверное имя пользователя или пароль', 'danger')
    return render_template('auth/login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('home'))