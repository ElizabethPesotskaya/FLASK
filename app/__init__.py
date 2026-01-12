from flask import Flask
from flask_login import LoginManager
from app.auth.models import User
import app.db.db_logic as db_logic

login_manager = LoginManager()


def create_app():
    app = Flask(__name__)
    app.secret_key = "supersecretkey"

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    # регистрация blueprints
    from app.auth.views import auth_bp
    from app.survey.views import survey_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(survey_bp)

    return app


@login_manager.user_loader
def load_user(user_id):
    """Загрузка пользователя по ID из базы"""
    user = db_logic.get_user_by_id(user_id)
    if user:
        return User(user[0], user[1], user[2])
    return None
