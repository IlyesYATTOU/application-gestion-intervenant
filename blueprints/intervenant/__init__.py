from flask import Blueprint, render_template, url_for
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3


intervenant = Blueprint('intervenant', __name__, template_folder='templates')

def get_db():
    db = sqlite3.connect('static/database/BDD_PP2I.db')
    db.row_factory = sqlite3.Row
    return db

def create_or_get_competence(nom_competence):
    db = get_db()
    curseur = db.cursor()

    curseur.execute('SELECT IdCompetence FROM Competences WHERE nom = ?', (nom_competence,))
    row = curseur.fetchone()

    if row:
        db.close()
        return row['IdCompetence']

    curseur.execute('INSERT INTO Competences (nom) VALUES (?)', (nom_competence,))
    db.commit()
    competence_id = curseur.lastrowid
    db.close()
    return competence_id

def add_competence_to_intervenant(IdIntervenant, nom_competence, niveau):
    db = get_db()
    curseur = db.cursor()
    
    curseur.execute("""
    SELECT IdCompetences FROM Intervenant WHERE IdIntervenant = ?
    """, (IdIntervenant,))

    if curseur.fetchone():
        db.close()
        return False

    curseur.execute("INSERT INTO CompetencesIntervenant DEFAULT VALUES")
    id_acquisition = curseur.lastrowid

    curseur.execute("""
    INSERT INTO Competences (IdCompetence, Nom, niveau)
    VALUES (?, ?, ?)
    """, (id_acquisition, nom_competence, niveau))

    curseur.execute("""
    UPDATE Intervenant
    SET IdCompetences = ?
    WHERE IdIntervenant = ?
    """, (id_acquisition, IdIntervenant))

    db.commit()
    db.close()
    return True


def ajout_intervenant(nom, email, competences):
    db = get_db()
    curseur = db.cursor()
    res = curseur.execute("SELECT MAX(IdIntervenant) FROM Intervenant").fetchone()
    id = res[0] if res[0] is not None else 0
    curseur.execute("INSERT INTO Intervenant (IdIntervenant, NomIntervenant, EmailIntervenant, IdCompetences) VALUES (?, ?, ?, ?)", (id + 1, nom, email, competences))
    db.commit()
    db.close() 

@intervenant.route('/intervenant_form.html')
def intervenant_form():
    db = get_db()
    curseur = db.cursor()
    curseur.execute("SELECT IdCompetence, nom FROM Competences ORDER BY nom")
    competences = curseur.fetchall()
    db.close()

    return render_template(
        'intervenant_form.html',
        competences=competences,
        nom=request.args.get('nom', ''),
        email=request.args.get('email', '')
    )

@intervenant.route('/intervenants.html')
def intervenants():
    db = get_db()
    curseur = db.cursor()

    curseur.execute("""
    SELECT i.IdIntervenant, i.NomIntervenant, i.EmailIntervenant,
           c.Nom AS competence, c.niveau
    FROM Intervenant i
    LEFT JOIN CompetencesIntervenant ci ON i.IdCompetences = ci.IdAquicisionCompetences
    LEFT JOIN Competences c ON ci.IdAquicisionCompetences = c.IdCompetence
    ORDER BY i.IdIntervenant
    """)
    
    rows = curseur.fetchall()
    db.close()

    intervenants_dict = {}
    for row in rows:
        id_int = row['IdIntervenant']
        if id_int not in intervenants_dict:
            intervenants_dict[id_int] = {
                'id': row['IdIntervenant'],
                'nom': row['NomIntervenant'],
                'email': row['EmailIntervenant'],
                'competences': []
            }
        if row['competence']:
            intervenants_dict[id_int]['competences'].append(f"{row['competence']} ({row['niveau']}/10)")
    intervenants_list = list(intervenants_dict.values())

    return render_template('intervenants.html', intervenants=intervenants_list)


@intervenant.route('/submit_intervenant', methods=['POST'])
def submit_intervenant():
    nom = request.form.get('nom')
    email = request.form.get('email')
    competence_id = request.form.get('competence_id')
    niveau = request.form.get('niveau')

    ajout_intervenant(nom, email, competence_id)

    db = get_db()
    curseur = db.cursor()
    id_intervenant = curseur.execute(
        "SELECT MAX(IdIntervenant) FROM Intervenant"
    ).fetchone()[0]
    db.close()

    add_competence_to_intervenant(id_intervenant, competence_id, niveau)
    return redirect(url_for('home.accueil'))

    
@intervenant.route('/ajout_competence', methods=['POST'])
def ajout_competence():
    nom_competence = request.form.get('new_competence')
    nom = request.form.get('nom')
    email = request.form.get('email')

    if not nom_competence:
        flash("Nom de compétence invalide")
        return redirect(url_for('intervenant.intervenant_form'))

    create_or_get_competence(nom_competence)
    flash("Compétence ajoutée avec succès")
    return render_template(
        'intervenant_form.html',
        nom=nom,
        email=email
    )