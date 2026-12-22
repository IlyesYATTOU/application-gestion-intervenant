from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from blueprints.db import get_db
import requests
import sqlite3
from blueprints.authentification import verif_mdp, hash_mdp
import uuid



profil = Blueprint('profil', __name__, template_folder='templates')


"""profil utilisateur"""

@profil.route('/profil_user', methods=['GET'])
@login_required
def profil_user():
    return render_template('profil_user.html')

@profil.route('/utilisateur_edit', methods=['POST'])
@login_required
def utilisateur_edit():
    nom = request.form.get('nom')
    prenom = request.form.get('prenom')
    email = request.form.get('email')

    donnees = {
        'nom': nom,
        'prenom': prenom,
        'email': email}

    response = requests.put(url_for('api.ModifProfilUser', IdUtilisateur=current_user.id, _external=True), json=donnees)

    if response.status_code == 200:
        flash('Profil mis à jour !', 'success')
    else:
        flash('Erreur lors de la mise à jour du profil.', 'error')

    return redirect(url_for('profil.profil_user'))

@profil.route('/modif_mdp1', methods=['GET', 'POST'])
@login_required
def modif_mdp1():
    if request.method == 'POST':
        ancien_mdp = request.form.get('ancien_mdp')

        db = get_db()
        db.row_factory = sqlite3.Row
        cur=db.cursor()
        res = cur.execute('SELECT * FROM Utilisateur WHERE IdAlt = ?', (current_user.get_id(),))
        user = res.fetchone()

        if user is None:
            flash('Erreur: utilisateur non trouvé.', 'error')
            return render_template('modif_mdp1.html')

        if verif_mdp(user['MdpUtilisateur'], ancien_mdp):
            return redirect(url_for('profil.modif_mdp2'))
        else:
            flash('Mauvais mot de passe.', 'error')
    return render_template('modif_mdp1.html')

@profil.route('/modif_mdp2', methods=['GET', 'POST'])
@login_required
def modif_mdp2():
    if request.method == 'POST':
        nouveau_mdp = request.form.get('nouveau_mdp')
        confirmer_mdp = request.form.get('confirmer_mdp')

        if nouveau_mdp != confirmer_mdp:
            flash('Les mots de passe ne correspondent pas.', 'error')
            return render_template('modif_mdp2.html')

        hashed_mdp = hash_mdp(nouveau_mdp)
        new_idalt= str(uuid.uuid4())
        
        db = get_db()
        c = db.cursor()
        c.execute(
            """
            UPDATE Utilisateur  
            SET MdpUtilisateur = ?, IdAlt =?
            WHERE IdUtilisateur = ?
            """,
            (hashed_mdp, new_idalt, current_user.id))

        db.commit()

        flash('Mot de passe mis à jour avec succès !', 'success')
        return redirect(url_for('authentification.login'))

    return render_template('modif_mdp2.html')




"""profil intervenant"""

@profil.route('/profil_intervenant', methods=['GET'])
@login_required
def profil_intervenant():
    intervenant_id = request.args.get('id', type=int)
    if intervenant_id is None:
        return redirect('/intervenants')
    competences = requests.get(url_for("api.getcompetences",id=intervenant_id, _external=True)).json()
    disponibilite = requests.get(url_for("api.get_dispo",IdIntervenant=intervenant_id, _external=True)).json()
    listcompetences = requests.get(url_for("api.list_competences", _external=True)).json()
    data=requests.get(url_for("api.infoIntervenant", IdIntervenant=intervenant_id, _external=True)).json()
    return render_template('profil_intervenant.html', competences=competences, listcompetences=listcompetences, data=data, disponibilite=disponibilite)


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

"""competences"""
@profil.route('/competences_ajout', methods=['POST'])
@login_required
def competences_ajout():
    intervenant_id = request.form.get('id')
    idcompetence = request.form.get('competence')
    note = request.form.get('note')
    new_competence = request.form.get('new_competence')

    if new_competence:
        response = requests.post(url_for('api.ajout_nouvelle_competence', _external=True), json={'Nomcompetence': new_competence})
        if response.status_code == 200:
            flash('Nouvelle compétence ajoutée!', 'success')
        else:
            flash("Erreur lors de l'ajout de la nouvelle compétence.", 'error')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))    


    if not idcompetence:
        flash("Veuillez sélectionner une compétence.", 'error')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))
    if not note:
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
        flash('Compétence ajoutée!', 'success')
    else:
        flash("Erreur lors de l'ajout de la compétence.", 'error')

    return redirect(url_for('profil.profil_intervenant', id=intervenant_id))


@profil.route('/competences_supp', methods=['POST'])
@login_required
def competences_supp():
    intervenant_id = request.form.get('id')
    IdCompetence = request.form.get('competence_id')
    competence = request.form.get('competence_name')

    data = { 'IdIntervenant': intervenant_id,
    'IdCompetence': IdCompetence
    }

    response = requests.delete(url_for('api.supp_competence', _external=True), json=data )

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

    response = requests.put(url_for('api.modifcompetence', _external=True), json=donnees)

    if response.status_code == 200:
        flash(f'Compétence {competence} modifiée  !', 'success')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))      

    else:
        flash(f'Erreur lors de la mise à jour de la compétence {competence}.', 'error')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))
   

"""disponibilites"""

@profil.route('/dispo_ajout', methods=['POST'])
@login_required
def dispo_ajout(): 
    intervenant_id = request.form.get('id') 
    date_debut = request.form.get('debut')
    date_fin = request.form.get('fin')

    if date_debut > date_fin:
        flash("La date de début doit être antérieure à la date de fin.", 'error')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))

    donnees = {
        'intervenant_id': intervenant_id,
        'debut': date_debut,
        'fin': date_fin}

    response = requests.post(url_for('api.add_dispo', _external=True), json=donnees)

    if response.status_code == 201:
        flash('Créneau ajouté!', 'success')
    else:
        flash("Erreur lors de l'ajout du créneau.", 'error')

    return redirect(url_for('profil.profil_intervenant', id=intervenant_id))

     
@profil.route('/dispo_supp', methods=['POST'])
@login_required
def dispo_supp():
    intervenant_id = request.form.get('id')
    IdDispo = request.form.get('iddispo')  

    response = requests.delete(url_for('api.supp_dispo', IdDispo=IdDispo, _external=True))

    if response.status_code == 200:
        flash('Créneau supprimé !', 'success')
    else:
        flash("Erreur lors de la suppression du créneau.", 'error')

    return redirect(url_for('profil.profil_intervenant', id=intervenant_id))


@profil.route('/dispo_edit', methods=['POST'])
@login_required
def dispo_edit():
    intervenant_id = request.form.get('id')
    IdDispo = request.form.get('iddispo')
    debut = request.form.get('debut')
    fin = request.form.get('fin')

    if debut > fin:
        flash("La date de début doit être antérieure à la date de fin.", 'error')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))

    donnees = {
        'debut': debut,
        'fin': fin}

    response = requests.put(url_for('api.edit_dispo',IdDispo=IdDispo, _external=True), json=donnees)

    if response.status_code == 200:
        flash('Créneau modifié!', 'success')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))      

    else:
        flash('Erreur lors de la mise à jour du créneau.', 'error')
        return redirect(url_for('profil.profil_intervenant', id=intervenant_id))
