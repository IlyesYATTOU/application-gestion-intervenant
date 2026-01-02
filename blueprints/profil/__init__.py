from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from blueprints.db import get_db
import requests

from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Email

profil = Blueprint('profil', __name__, template_folder='templates')


"""profil utilisateur"""
#wtform
class modifprofil(FlaskForm):
    nom = StringField('Nom', validators=[DataRequired()])
    prenom = StringField('Prénom', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])

@profil.route('/profil_user', methods=['GET', 'POST'])
@login_required
def profil_page():
    if request.method == 'POST':
        #jsp
        return redirect(url_for('profil.profil_page'))

    return render_template('profil_user.html', form=modifprofil())





"""profil intervenant"""

@profil.route('/profil_intervenant', methods=['GET'])
@login_required
def profil_intervenant():
    intervenant_id = request.args.get('id')
    competences = requests.get(url_for("api.getcompetences",id=intervenant_id, _external=True)).json()
    data=requests.get(url_for("api.infoIntervenant", IdIntervenant=intervenant_id, _external=True)).json()
    return render_template('profil_intervenant.html', competences=competences, data=data)

@profil.route('/intervenant_edit', methods=['POST'])
@login_required
def intervenant_edit():
    intervenant_id = request.form.get('id')
    nom = request.form.get('nom')
    prenom = request.form.get('prenom')
    email = request.form.get('email')
    lien = request.form.get('lien')
    temps = request.form.get('temps')

    donnees = {
        'nom': nom,
        'prenom': prenom,
        'email': email,
        'temps': temps,
        'lien': lien
    }

    response = requests.put(url_for('api.ModifProfilIntervenant', IdIntervenant=intervenant_id, _external=True), json=donnees)

    if response.status_code == 200:
        flash('Profil mis à jour avec succès !', 'success')
    else:
        flash('Erreur lors de la mise à jour du profil.', 'error')

    return redirect(url_for('profil.profil_intervenant', id=intervenant_id))

# @profil.route('/competence_edit', methods=['POST'])
# @login_required