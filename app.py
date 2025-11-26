from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'A_CONFIGURER'  # Si j'ai bien compris, c'est utile quand je veux reset mes sessions. Cela répond à la partie "Authentification simple".

def get_db():
    db = sqlite3.connect('database/client.db')
    return db

def ajout_client(nom, prenom, email, age):
    db = get_db()
    curseur = db.cursor()
    res = curseur.execute("SELECT MAX(id) FROM clients").fetchone()
    id = res[0] if res[0] is not None else 0
    curseur.execute("INSERT INTO clients (id, nom, prenom, email, age) VALUES (?, ?, ?, ?, ?)", (id + 1, nom, prenom, email, age))
    db.commit()
    db.close()

@app.route('/')
def index():
    return render_template('main.html')

@app.route('/client_form.html')
def client_form():
    return render_template('client_form.html')

@app.route('/reset', methods=['POST'])
def reset():
    session.pop('noms_prenoms', None)  # Supprime la liste des noms et prénoms de la session
    flash("Données réinitialisées !", "info")
    return redirect(url_for('index'))

@app.route('/submit_client', methods=['POST'])
def submit():
    nom = request.form.get('nom')
    prenom = request.form.get('prenom')
    email = request.form.get('email')
    age = request.form.get('age')
    action = request.form.get('action')

    if nom and prenom:  # Si un nom et un prénom sont soumis
        session['noms_prenoms'] = session.get('noms_prenoms', []) + [{'nom': nom, 'prenom': prenom}]

    if action == 'formulaire': # Si le formulaire est soumis
        ajout_client(nom, prenom, email, age)
        return redirect(url_for('client_form'))
    else:
        return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)

