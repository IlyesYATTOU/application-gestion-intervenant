from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'A_CONFIGURER'  # Si j'ai bien compris, c'est utile quand je veux reset mes sessions. Cela répond à la partie "Authentification simple".

def get_db(): # Récupère la base de données
    db = sqlite3.connect('database/database.db')
    return db 


def ajout_client(nom, email, mdp, secteur): # Récupère les données de la db à la fin du formulaire
    db = get_db()
    curseur = db.cursor()
    res = curseur.execute("SELECT MAX(id) FROM clients").fetchone()
    id = res[0] if res[0] is not None else 0
    curseur.execute("INSERT INTO clients (id, nom, email, mdp, secteur) VALUES (?, ?, ?, ?, ?)", (id + 1, nom, email, mdp, secteur))
    db.commit()
    db.close()

def ajout_intervenant(nom, email, mdp, competences): # Récupère les données de la db à la fin du formulaire
    db = get_db()
    curseur = db.cursor()
    res = curseur.execute("SELECT MAX(id) FROM intervenants").fetchone()
    id = res[0] if res[0] is not None else 0
    curseur.execute("INSERT INTO intervenants (id, nom, email, mdp, competences) VALUES (?, ?, ?, ?, ?)", (id + 1, nom, email, mdp, competences))
    db.commit()
    db.close()

@app.route('/') # Affiche la page d'accueil
def index():
    return render_template('main.html')

@app.route('/client_form.html') # Affiche la page de création de clients
def client_form():
    return render_template('client_form.html')

@app.route('/intervenant_form.html')
def intervenant_form():
    return render_template('intervenant_form.html')

# Clients

@app.route('/clients.html') # Affiche la liste de clients
def clients():
    db = get_db()
    curseur = db.cursor()
    curseur.execute("SELECT id, nom, email, mdp, secteur FROM clients")
    clients_list = curseur.fetchall() # Crée une liste qui contient toutes les infos
    db.commit()
    db.close()
    return render_template('/clients.html', clients=clients_list)


@app.route('/delete_clients', methods=['POST']) # Supprime la liste des clients
def delete_clients():
    db = get_db()
    curseur = db.cursor()
    curseur.execute("DELETE FROM clients")
    db.commit()
    db.close()
    flash("Tous les clients ont été supprimés !", 'info')
    return redirect(url_for('index'))

@app.route('/submit_client', methods=['POST']) # Récupère les données du formulaire puis les envoie dans la db
def submit_client():
    nom = request.form.get('nom')
    email = request.form.get('email')
    mdp = request.form.get('mdp')
    secteur = request.form.get('secteur')
    action = request.form.get('action')

    if action == 'formulaire': # Si le formulaire est soumis
        ajout_client(nom, email, mdp, secteur)
        return redirect(url_for('index'))
    

# Intervenants

@app.route('/intervenants.html') # Affiche la liste de intervenants
def intervenants():
    db = get_db()
    curseur = db.cursor()
    curseur.execute("SELECT id, nom, email, mdp, competences FROM intervenants")
    intervenants_list = curseur.fetchall() # Crée une liste qui contient toutes les infos
    db.commit()
    db.close()
    return render_template('/intervenants.html', intervenants=intervenants_list)

@app.route('/submit_intervenant', methods=['POST']) # Récupère les données du formulaire puis les envoie dans la db
def submit_intervenant():
    nom = request.form.get('nom')
    email = request.form.get('email')
    mdp = request.form.get('mdp')
    competences = request.form.get('competences')
    action = request.form.get('action')

    if action == 'formulaire': # Si le formulaire est soumis
        ajout_intervenant(nom, email, mdp, competences)
        return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)

