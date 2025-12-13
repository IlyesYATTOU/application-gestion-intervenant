from flask import Blueprint, render_template, url_for
from blueprints.api import ApiRecuperationClient
import requests

home = Blueprint('home', __name__, template_folder='templates')

@home.route('/')
def home_():
    return render_template('accueil.html')





@home.route('/accueil', methods=['GET'])
def accueil():
    data = requests.get(url_for("api.ApiRecuperationClient", _external=True))
    data = data.json()
    return render_template('accueil.html', data = data)


    #[ 
    #    ['nom' 'prenom' 'commanditaire'],
    #]



@home.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@home.route('/projects')
def projects():
    return render_template('projects.html')

