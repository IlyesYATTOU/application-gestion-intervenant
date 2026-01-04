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
    if db is None: # On récupère la db et on précise qu'elle est open au cas où
        db = get_db()
        close_db = True
    
    curseur = db.cursor()
    curseur.execute('SELECT IdCompetence FROM Competences WHERE nom = ?', (nom_competence,))
    # On vérifie si la compétence existe déjà et on donne son Id
    row = curseur.fetchone()

    if row: # Si la compétence existe déjà, alors on peut ajouter son Id et on ferme la db
        if close_db:
            db.close()
        return row['IdCompetence']

    curseur.execute('INSERT INTO Competences (nom) VALUES (?)', (nom_competence,))
    # Comme la db a été fermée si ça existait, on sait qu'ici la compétence n'existe pas donc on l'ajoute
    db.commit()
    competence_id = curseur.lastrowid
    # Ca renvoie l'id de la dernière compétence
    
    if close_db:
        db.close() # Toujours fermer TT 
    return competence_id

def add_competence_to_intervenant(IdIntervenant, competence_id, niveau, db=None):
    close_db = False
    if db is None: # idem que pour la fonction create_or_get_competence
        db = get_db()
        close_db = True
    
    curseur = db.cursor()
    
    curseur.execute("""
    INSERT INTO CompetencesIntervenant (IdIntervenant, IdCompetence, niveau)
    VALUES (?, ?, ?)
    """, (IdIntervenant, competence_id, niveau)) 
    # On vient d'ajouter la compétence et son niveau à l'intervenant 

    if close_db:
        db.commit()
        db.close() # On oublie pas...
    return True


def ajout_intervenant(nom, email): # En vrai c'est self-explanatory
    db = get_db()
    curseur = db.cursor()
    curseur.execute("INSERT INTO Intervenant (NomIntervenant, EmailIntervenant) VALUES (?, ?)", (nom, email))
    db.commit()
    db.close() 

@intervenant.route('/intervenant_form')
def intervenant_form():
    db = get_db()
    curseur = db.cursor()
    curseur.execute("SELECT IdCompetence, nom FROM Competences ORDER BY nom")
    competences = curseur.fetchall()
    # On trie les compétences par ordre alphabétique pour afficher proprement
    db.close()

    return render_template(
        'intervenant_form.html',
        competences=competences
    )

@intervenant.route('/intervenants')
def intervenants():
    db = get_db()
    curseur = db.cursor()

    curseur.execute("""
    SELECT i.IdIntervenant, i.NomIntervenant, i.EmailIntervenant, i.TempsAConsacrer, i.LienDrive,
           GROUP_CONCAT(c.nom || ' (' || ci.note || '/10)', ', ') AS competences
    FROM Intervenant i
    LEFT JOIN CompetencesIntervenant ci ON i.IdIntervenant = ci.IdIntervenant
    LEFT JOIN Competences c ON ci.IdCompetence = c.IdCompetence
    GROUP BY i.IdIntervenant
    ORDER BY i.IdIntervenant
    """)
    # Group_concat permet de rassembler les compétences sous la forme "Compétence (niveau/10), Compétence2 (niveau2/10), etc."
    
    rows = curseur.fetchall()
    db.close()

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
def submit_intervenant():
    nom = request.form.get('nom')
    email = request.form.get('email')
    disponibilite = request.form.get('disponibilite')
    lien_drive = request.form.get('lien_drive')
    competence_ids = request.form.getlist('competence_id')
    niveaux = request.form.getlist('niveau')

    dates_debut = request.form.getlist('date_debut')
    dates_fin = request.form.getlist('date_fin')


    db = get_db()
    curseur = db.cursor()
    curseur.execute("""
    INSERT INTO Intervenant (NomIntervenant, EmailIntervenant, TempsAConsacrer, LienDrive)
    VALUES (?, ?, ?, ?)
    """, (nom, email, disponibilite, lien_drive))


    # On ajoute l'intervenant
    db.commit()
    id_intervenant = curseur.lastrowid
    # On récupère son Id qui a été auto-généré

    for competence_id, niveau in zip(competence_ids, niveaux):
        # Zip fait des couples (competence_id, niveau) à chaque itération genre id1 avec niveau1 avec id1 = competence_ids[0] et niveau1 = niveaux[0]
        if competence_id and niveau:
            add_competence_to_intervenant(id_intervenant, int(competence_id), int(niveau), db)
    
    for date_debut, date_fin in zip(dates_debut, dates_fin):
        if date_debut and date_fin:
            data = {
                'date_debut': date_debut,
                'date_fin': date_fin
            }
            response = requests.put(url_for('api.ajout_disponibilite_intervenant', IdIntervenant=id_intervenant, _external=True), json=data)


    db.commit()
    db.close() # On oublie pas de fermer la db
    return redirect(url_for('home.accueil'))

    
@intervenant.route('/ajout_competence', methods=['POST'])
def ajout_competence():
    nom_competence = request.form.get('new_competence')
    nom = request.form.get('nom')
    email = request.form.get('email')

    if not nom_competence:
        return redirect(url_for('intervenant.intervenant_form'))

    create_or_get_competence(nom_competence) 
    # Soit elle existe et on récupère son Id, soit on la crée
    
    db = get_db()
    curseur = db.cursor()
    curseur.execute("SELECT IdCompetence, nom FROM Competences ORDER BY nom")
    # On trie les compétences par ordre alphabétique pour afficher proprement, comme avant
    competences = curseur.fetchall()
    db.close()
    
    return render_template(
        'intervenant_form.html',
        competences=competences,
    )