from flask_caching import Cache
from flask_jwt_extended import JWTManager
from flask_login import LoginManager

cache = Cache()
login_manager = LoginManager()
jwt = JWTManager()

