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
    listcompetences = requests.get(url_for("api.list_competences", _external=True)).json()
    data=requests.get(url_for("api.infoIntervenant", IdIntervenant=intervenant_id, _external=True)).json()
    return render_template('profil_intervenant.html', competences=competences, listcompetences=listcompetences, data=data)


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
        'lien': lien}

    response = requests.put(url_for('api.ModifProfilIntervenant', IdIntervenant=intervenant_id, _external=True), json=donnees)

    if response.status_code == 200:
        flash('Profil mis à jour avec succès !', 'success')
    else:
        flash('Erreur lors de la mise à jour du profil.', 'error')

    return redirect(url_for('profil.profil_intervenant', id=intervenant_id))


@profil.route('/competences_ajout', methods=['POST'])
@login_required
def competences_ajout():
    intervenant_id = request.form.get('id')
    idcompetence = request.form.get('competence')
    competence = request.form.get('competence_name')
    note = request.form.get('note')
    new_competence = request.form.get('new_competence')

    if new_competence:
        response = requests.post(url_for('api.ajout_nouvelle_competence', _external=True), json={'Nomcompetence': new_competence})
        if response.status_code == 200:
            flash('Nouvelle compétence ajoutée!', 'success')
        else:
            flash("Erreur lors de l'ajout de la nouvelle compétence.", 'error')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))    


    if idcompetence is None:
        flash("Veuillez sélectionner une compétence.", 'error')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))
    if note is None:
        flash("Veuillez entrer une note.", 'error')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))
    
    donnees = {
    'IdIntervenant': intervenant_id,
    'IdCompetence': idcompetence,
    'Note': note}

    competences_intervenant = requests.get(url_for("api.getcompetences",id=intervenant_id, _external=True)).json()
    
    if int(idcompetence) in [c[2] for c in competences_intervenant]:
        flash("Cette compétence est déjà associée à l'intervenant.", 'error')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))

    response = requests.post(url_for('api.AjoutCompetenceIntervenant', IdIntervenant=intervenant_id, _external=True), json=donnees)

    if response.status_code == 200:
        flash(f'Compétence {competence} ajoutée!', 'success')
    else:
        flash("Erreur lors de l'ajout de la compétence.", 'error')

    return redirect(url_for('profil.profil_intervenant', id=intervenant_id))

@profil.route('/competences_supp', methods=['POST'])
@login_required
def competences_supp():
    intervenant_id = request.form.get('id')
    idcompetence = request.form.get('competence_id')
    competence = request.form.get('competence_name')
    data = {
    'IdIntervenant': intervenant_id,
    'IdCompetence': idcompetence}

    response = requests.delete(url_for('api.supp_competence', _external=True), json=data)

    if response.status_code == 200:
        flash(f'Compétence {competence} supprimée!', 'success')
    else:
        flash("Erreur lors de la suppression de la compétence.", 'error')

    return redirect(url_for('profil.profil_intervenant', id=intervenant_id))

@profil.route('/competence_edit', methods=['POST'])
@login_required
def competences_edit():
    intervenant_id = request.form.get('id')
    idcompetence = request.form.get('competence_id')
    competence = request.form.get('competence')
    note = request.form.get('note')

    donnees = {
        'IdIntervenant': intervenant_id,
        'IdCompetence': idcompetence,
        'Note': note}
    print(donnees)
    response = requests.put(url_for('api.modifcompetence', _external=True), json=donnees)

    if response.status_code == 200:
        flash(f'Compétence {competence} modifiée  !', 'success')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))      

    else:
        flash(f'Erreur lors de la mise à jour de la compétence {competence}.', 'error')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))

    




# @profil.route('/competence_edit', methods=['POST'])
# @login_required
# def competences_edit():
#     intervenant_id = request.form.get('id')
#     competences = request.form.getlist('competence')
#     niveaux = request.form.getlist('niveau')

#     donnees = {
#         'competences': [{'competence': c, 'niveau': n} for c, n in zip(competences, niveaux)]
#     }

#     response = requests.put(url_for('api.ModifCompetencesIntervenant', IdIntervenant=intervenant_id, _external=True), json=donnees)

#     if response.status_code == 200:
#         flash('Compétences mises à jour avec succès !', 'success')
#     else:
#         flash('Erreur lors de la mise à jour des compétences.', 'error')

#     return redirect(url_for('profil.profil_intervenant', id=intervenant_id))

