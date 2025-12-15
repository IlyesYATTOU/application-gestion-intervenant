from flask import Blueprint, render_template, url_for
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3


intervenant = Blueprint('intervenant', __name__, template_folder='templates')

def get_db():
    db = sqlite3.connect('static/database/BDD_PP2I.db')
    db.row_factory = sqlite3.Row
    return db

def create_or_get_competence(nom_competence, db=None):
    close_db = False
    if db is None:
        db = get_db()
        close_db = True
    
    curseur = db.cursor()
    curseur.execute('SELECT IdCompetence FROM Competences WHERE nom = ?', (nom_competence,))
    row = curseur.fetchone()

    if row:
        if close_db:
            db.close()
        return row['IdCompetence']

    curseur.execute('INSERT INTO Competences (nom) VALUES (?)', (nom_competence,))
    db.commit()
    competence_id = curseur.lastrowid
    
    if close_db:
        db.close()
    return competence_id

def add_competence_to_intervenant(IdIntervenant, competence_id, niveau, db=None):
    close_db = False
    if db is None:
        db = get_db()
        close_db = True
    
    curseur = db.cursor()
    
    curseur.execute("""
    INSERT INTO CompetencesIntervenant (IdCompetence, Competences)
    VALUES (?, ?)
    """, (competence_id, niveau))
    db.commit()
    id_acquisition = curseur.lastrowid
    
    curseur.execute("""
    UPDATE Intervenant
    SET IdCompetences = ?
    WHERE IdIntervenant = ?
    """, (id_acquisition, IdIntervenant))

    if close_db:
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
            intervenants_dict[id_int]['competences'].append({
                'nom': row['competence'],
                'niveau': row['niveau'] if row['niveau'] else 0
            })
    intervenants_list = list(intervenants_dict.values())

    return render_template('intervenants.html', intervenants=intervenants_list)


@intervenant.route('/submit_intervenant', methods=['POST'])
def submit_intervenant():
    nom = request.form.get('nom')
    email = request.form.get('email')
    competence_ids = request.form.getlist('competence_id')
    niveaux = request.form.getlist('niveau')

    db = get_db()
    curseur = db.cursor()
    curseur.execute("""
    INSERT INTO Intervenant (NomIntervenant, EmailIntervenant)
    VALUES (?, ?)
    """, (nom, email))
    db.commit()
    id_intervenant = curseur.lastrowid

    for competence_id, niveau in zip(competence_ids, niveaux):
        if competence_id and niveau:
            add_competence_to_intervenant(id_intervenant, int(competence_id), int(niveau), db)

    db.commit()
    db.close()
    
    flash("Intervenant ajouté avec succès")
    return redirect(url_for('home.accueil'))

    
@intervenant.route('/ajout_competence', methods=['POST'])
def ajout_competence():
    nom_competence = request.form.get('new_competence')
    nom = request.form.get('nom')
    email = request.form.get('email')

    if not nom_competence:
        return redirect(url_for('intervenant.intervenant_form'))

    create_or_get_competence(nom_competence)
    
    db = get_db()
    curseur = db.cursor()
    curseur.execute("SELECT IdCompetence, nom FROM Competences ORDER BY nom")
    competences = curseur.fetchall()
    db.close()
    
    return render_template(
        'intervenant_form.html',
        competences=competences,
        nom=nom,
        email=email
    )