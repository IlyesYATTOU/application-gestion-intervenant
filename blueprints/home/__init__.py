from flask import Blueprint, render_template, url_for, redirect
import requests
from flask_login import login_required


home = Blueprint('home', __name__, template_folder='templates')

@home.route('/')
@login_required
def home_():
    return redirect(url_for('home.accueil'))


@home.route('/accueil', methods=['GET'])
@login_required
def accueil():
    data = requests.get(url_for("api.ApiRecuperationClientProjetAvancement", _external=True))
    data = data.json()
    return render_template('accueil.html', data = data)
