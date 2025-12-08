from flask import Blueprint, render_template, url_for

home = Blueprint('home', __name__, template_folder='templates')

@home.route('/')
def home_():
    return render_template('accueil.html')

@home.route('/accueil')
def accueil():
    return render_template('accueil.html')

@home.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@home.route('/projects')
def projects():
    return render_template('projects.html')