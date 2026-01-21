from flask import Blueprint

# Initializes an admin blueprint
bp_admin = Blueprint('bp_admin', __name__, template_folder='templates', static_folder='static', static_url_path='/bp_admin/static')

# Imports the routes for the admin blueprint
from app.bp_admin import routes 