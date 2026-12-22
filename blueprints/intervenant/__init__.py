from flask import Blueprint, render_template, url_for
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DateField, SubmitField, SelectMultipleField
from wtforms.validators import DataRequired, ValidationError
import requests
import sqlite3
from blueprints.db import get_db
from flask_login import login_required, current_user


intervenant = Blueprint('intervenant', __name__, template_folder='templates')

def create_or_get_competence(nom_competence, db=None):
    close_db = False
    if db is None: # On récupère la db et on précise qu'elle est open au cas où
        db = get_db()
        db.row_factory=sqlite3.Row
        close_db = True
    
    curseur = db.cursor()
    curseur.execute('SELECT IdCompetence FROM Competences WHERE Nom = ?', (nom_competence,))
    # On vérifie si la compétence existe déjà et on donne son Id
    row = curseur.fetchone()

    if row: # Si la compétence existe déjà, alors on peut ajouter son Id et on ferme la db
        if close_db:
            curseur.close()
        return row['IdCompetence']

    curseur.execute('INSERT INTO Competences (Nom) VALUES (?)', (nom_competence,))
    # Comme la db a été fermée si ça existait, on sait qu'ici la compétence n'existe pas donc on l'ajoute
    db.commit()
    competence_id = curseur.lastrowid
    # Ca renvoie l'id de la dernière compétence
    
    if close_db:
        curseur.close() # Toujours fermer TT 
    return competence_id

def add_competence_to_intervenant(IdIntervenant, competence_id, note, db=None):
    close_db = False
    if db is None: # idem que pour la fonction create_or_get_competence
        db = get_db()
        db.row_factory=sqlite3.Row
        close_db = True
    
    curseur = db.cursor()
    
    curseur.execute("""
    INSERT INTO CompetencesIntervenant (IdIntervenant, IdCompetence, Note)
    VALUES (?, ?, ?)
    """, (IdIntervenant, competence_id, note)) 
    # On vient d'ajouter la compétence et son niveau à l'intervenant 

    if close_db:
        db.commit()
        curseur.close() # On oublie pas...
    return True


def ajout_intervenant(nom, email): # En vrai c'est self-explanatory
    db = get_db()
    db.row_factory=sqlite3.Row
    curseur = db.cursor()
    curseur.execute("INSERT INTO Intervenant (NomIntervenant, EmailIntervenant) VALUES (?, ?)", (nom, email))
    db.commit()
    curseur.close() 

@intervenant.route('/intervenant_form')
@login_required
def intervenant_form():
    db = get_db()
    db.row_factory=sqlite3.Row
    curseur = db.cursor()
    curseur.execute("SELECT IdCompetence, Nom FROM Competences ORDER BY Nom")
    competences = curseur.fetchall()
    # On trie les compétences par ordre alphabétique pour afficher proprement
    curseur.close()

    return render_template('intervenant_form.html',competences=competences)

@intervenant.route('/intervenants')
@login_required
def intervenants():
    db = get_db()
    db.row_factory=sqlite3.Row
    curseur = db.cursor()

    curseur.execute("""
    SELECT i.IdIntervenant, i.NomIntervenant, i.EmailIntervenant, i.TempsAConsacrer, i.LienDrive,
           GROUP_CONCAT(c.nom || ' (' || ci.Note || '/10)', ', ') AS competences
    FROM Intervenant i
    LEFT JOIN CompetencesIntervenant ci ON i.IdIntervenant = ci.IdIntervenant
    LEFT JOIN Competences c ON ci.IdCompetence = c.IdCompetence
    GROUP BY i.IdIntervenant
    ORDER BY i.IdIntervenant
    """)
    # Group_concat permet de rassembler les compétences sous la forme "Compétence (niveau/10), Compétence2 (niveau2/10), etc."
    
    rows = curseur.fetchall()
    curseur.close()
    intervenants_list = []
    for row in rows:
        competences_str = row['competences'] if row['competences'] else "Aucune"
        intervenants_list.append({
            'id': row['IdIntervenant'],
            'nom': row['NomIntervenant'],
            'email': row['EmailIntervenant'],
            'temps_a_consacrer': row['TempsAConsacrer'],
            'lien_drive': row['LienDrive'],
            'competences': competences_str # Ce qu'on a reçu du Group_concat
        })
    return render_template('intervenants.html', intervenants=intervenants_list)


@intervenant.route('/submit_intervenant', methods=['POST'])
@login_required
def submit_intervenant():
    nom = request.form.get('nom')
    prenom = request.form.get('prenom')
    email = request.form.get('email')
    disponibilite = request.form.get('disponibilite')
    lien_drive = request.form.get('lien_drive')
    competence_ids = request.form.getlist('competence_id')
    niveaux = request.form.getlist('niveau')
    
    debut_list = request.form.getlist('date_debut')
    fin_list = request.form.getlist('date_fin')

    db = get_db()
    db.row_factory=sqlite3.Row
    curseur = db.cursor()
    curseur.execute("""
    INSERT INTO Intervenant (NomIntervenant, PrenomIntervenant, EmailIntervenant, TempsAConsacrer, LienDrive)
    VALUES (?, ?, ?, ?, ?)
    """, (nom, prenom, email, disponibilite, lien_drive))

    # On ajoute l'intervenant
    db.commit()
    id_intervenant = curseur.lastrowid
    # On récupère son Id qui a été auto-généré

    message= 'Intervenant ajouté!'

    for debut, fin in zip(debut_list, fin_list):
        if debut > fin:
            message = 'Intervenant ajouté! Mais certains créneaux de disponibilités n\'ont pas été ajoutées car la date de début est postérieure à la date de fin.'
            continue
        else: 
            donnees = {
            'intervenant_id': id_intervenant,
            'debut': debut,
            'fin': fin}
            response = requests.post(url_for('api.add_dispo', _external=True), json=donnees)

    for competence_id, note in zip(competence_ids, niveaux):
        # Zip fait des couples (competence_id, niveau) à chaque itération genre id1 avec niveau1 avec id1 = competence_ids[0] et niveau1 = niveaux[0]
        if competence_id and note:
            add_competence_to_intervenant(id_intervenant, int(competence_id), int(note), db)

    db.commit()
    curseur.close() # On oublie pas de fermer la db
    flash(message, 'success')
    return redirect(url_for('intervenant.intervenants'))

    
@intervenant.route('/ajout_competence', methods=['POST'])
@login_required
def ajout_competence():
    nom_competence = request.form.get('new_competence')
    nom = request.form.get('nom')
    email = request.form.get('email')

    if not nom_competence:
        return redirect(url_for('intervenant.intervenant_form'))

    create_or_get_competence(nom_competence) 
    # Soit elle existe et on récupère son Id, soit on la crée
    
    db = get_db()
    db.row_factory=sqlite3.Row
    curseur = db.cursor()
    curseur.execute("SELECT IdCompetence, Nom FROM Competences ORDER BY Nom")
    # On trie les compétences par ordre alphabétique pour afficher proprement, comme avant
    competences = curseur.fetchall()
    curseur.close()
    
    return render_template(
        'intervenant_form.html',
        competences=competences,
    )

class DeleteIntervenantForm(FlaskForm):
    IdIntervenant = SelectField("Intervenant à supprimer", choices=[], validators=[DataRequired()])
    submit = SubmitField("Supprimer l'intervenant")

@intervenant.route('/intervenant/supprimer', methods=['POST'])
@login_required
def SuppressionIntervenant():
    form = DeleteIntervenantForm()
    form.IdIntervenant.choices = [(str(intervenant[0]), intervenant[1]) for intervenant in requests.get(url_for("api.ApiRecuperationIntervenant", _external=True)).json()]
    
    if form.validate_on_submit():
        IdIntervenantPy = int(form.IdIntervenant.data)
        requests.delete(url_for("api.ApiSuppressionIntervenant", IdIntervenant=IdIntervenantPy, _external=True))
        flash('Intervenant supprimé !', 'success')
    else:
        flash("Erreur lors de la suppression de l'intervenant", 'error')
        
    return redirect(url_for('intervenant.intervenants'))