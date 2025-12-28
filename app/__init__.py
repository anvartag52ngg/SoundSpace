from flask import Flask


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'soundspace-secret-key'

    from app.controllers.auth_controller import auth_bp
    from app.controllers.audio_controller import audio_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(audio_bp)

    @app.route('/')
    def home():
        from flask import render_template, session
        return render_template('home.html')

    @app.route('/profile')
    def profile():
        from flask import session, redirect, url_for
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return "Профиль (в разработке)"

    return app