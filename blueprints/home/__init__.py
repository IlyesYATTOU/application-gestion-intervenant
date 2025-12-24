from flask import Blueprint , render_template

home = Blueprint('home', __name__, template_folder='templates')

@home.route('/')
def accueil():
    return render_template('accueil.html')

