from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from . import main_bp
#from app.bp_main import main_bp

#from models.database import db

#main_bp = Blueprint('main_bp', __name__, template_folder = "templates", static_folder ="static")

@main_bp.route('/')
@main_bp.route('/home')
def home():
    context = {'title':' this is the home page', 'main_heading':"Welcome to our salon"}
    return render_template('home.html', context = context)

@main_bp.route('/about')
def about():
    context = {'title': 'apropos', 'main_heading':" About Page "}
    return render_template('about.html', context = context)
