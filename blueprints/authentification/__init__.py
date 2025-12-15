from flask import Blueprint, render_template, url_for

authentification = Blueprint('authentification', __name__, template_folder='templates')


@authentification.route('/connexion', methods=['GET','POST'])
def connexion():
    print('lol')
    
    return render_template('connexion.html')
