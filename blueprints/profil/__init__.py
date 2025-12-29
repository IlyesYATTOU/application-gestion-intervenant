from flask import Blueprint , render_template
from flask_login import login_required, current_user

profil = Blueprint('profil', __name__, template_folder='templates')

@profil.route('/profil')
@login_required # à mettre pour truc restreint
def profil_page():
    return render_template('profil.html', id=current_user.id, email=current_user.email, nom=current_user.nom, prenom=current_user.prenom)