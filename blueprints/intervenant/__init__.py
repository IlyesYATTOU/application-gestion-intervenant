from flask import Blueprint, flash, redirect, render_template, request, url_for
import requests
import sqlite3
from blueprints.db import get_db
from flask_login import login_required


intervenant = Blueprint('intervenant', __name__, template_folder='templates')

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
    try:
        curseur.execute("""
        INSERT INTO Intervenant (NomIntervenant, PrenomIntervenant, EmailIntervenant, TempsAConsacrer, LienDrive)
        VALUES (?, ?, ?, ?, ?)
        """, (nom, prenom, email, disponibilite, lien_drive))
    except sqlite3.IntegrityError:
        flash("Impossible d'ajouter l'intervenant : cet email est déjà utilisé.", 'error')
        return redirect(url_for('intervenant.intervenant_form'))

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
            requests.post(url_for('api.add_dispo', _external=True), json=donnees)

    for competence_id, note in zip(competence_ids, niveaux):
        # Zip fait des couples (competence_id, niveau) à chaque itération genre id1 avec niveau1 avec id1 = competence_ids[0] et niveau1 = niveaux[0]
        if competence_id and note:
            # Si une compétence est choisie deux fois, la dernière note est gardée
            curseur.execute("""
            INSERT OR REPLACE INTO CompetencesIntervenant (IdIntervenant, IdCompetence, Note)
            VALUES (?, ?, ?)
            """, (id_intervenant, int(competence_id), int(note)))

    db.commit()
    curseur.close() # On oublie pas de fermer la db
    flash(message, 'success')
    return redirect(url_for('intervenant.intervenants'))
