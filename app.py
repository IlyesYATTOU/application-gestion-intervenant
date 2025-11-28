from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'A_CONFIGURER'  # Si j'ai bien compris, c'est utile quand je veux reset mes sessions. Cela répond à la partie "Authentification simple".

def get_db(): # Récupère la base de données
    db = sqlite3.connect('database/client.db')
    return db 

def ajout_client(nom, prenom, email, age, sexe): # Récupère les données de la db à la fin du formulaire
    db = get_db()
    curseur = db.cursor()
    res = curseur.execute("SELECT MAX(id) FROM clients").fetchone()
    id = res[0] if res[0] is not None else 0
    curseur.execute("INSERT INTO clients (id, nom, prenom, email, age, sexe) VALUES (?, ?, ?, ?, ?, ?)", (id + 1, nom, prenom, email, age, sexe))
    db.commit()
    db.close()

@app.route('/') # Affiche la page d'accueil
def index():
    return render_template('main.html')

@app.route('/client_form.html') # Affiche la page de création de clients
def client_form():
    return render_template('client_form.html')

@app.route('/clients.html') # Affiche la liste de clients
def clients():
    db = get_db()
    curseur = db.cursor()
    curseur.execute("SELECT prenom, nom, email, age, sexe FROM clients")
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
def submit():
    nom = request.form.get('nom')
    prenom = request.form.get('prenom')
    email = request.form.get('email')
    age = request.form.get('age')
    sexe = request.form.get('sexe')
    action = request.form.get('action')

    if action == 'formulaire': # Si le formulaire est soumis
        ajout_client(nom, prenom, email, age, sexe)
        return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)

