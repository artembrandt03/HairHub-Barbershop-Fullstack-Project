from flask import Blueprint

appointment_bp = Blueprint("appointment_bp", __name__, template_folder = "templates", static_folder ="static")

from . import routes