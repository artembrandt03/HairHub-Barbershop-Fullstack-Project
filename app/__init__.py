from flask import Flask
from config import Config
from flask_login import LoginManager
from app.bp_main import main_bp
from app.bp_appointment import appointment_bp
from app.bp_api import api_bp
from app.bp_user.routes import user_bp
from models.data_classes import User
from app.bp_admin import bp_admin    
from app.report_bp  import report_bp

from app.extensions import cache
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity, get_jwt

jwt = JWTManager()

def create_app():
    app = Flask(__name__, static_folder = 'static')
    app.config['SECRET_KEY'] = Config.SECRET_KEY
    app.config['CACHE_TYPE'] = Config.CACHE_TYPE

    app.config['JWT_SECRET_KEY'] = Config.JWT_SECRET_KEY
    app.config['JWT_ACCESS_TOKEN_EXPIRY'] = Config.JWT_ACCESS_TOKEN_EXPIRY
    
    login_manager = LoginManager()
    login_manager.login_view = "user_bp.login"
    login_manager.login_message_category = "error"
    login_manager.init_app(app)

    cache.init_app(app)

    jwt.init_app(app)
    # Load user for session management
    @login_manager.user_loader
    def load_user(user_id):
        return User.get_user_by_id(user_id)

    app.register_blueprint(main_bp)
    app.register_blueprint(appointment_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(bp_admin)
    app.register_blueprint(report_bp)

    return app