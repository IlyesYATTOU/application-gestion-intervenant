from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import secrets
from flask import Flask, render_template, request, g, redirect, url_for
from wtforms import StringField, TextAreaField, SelectField, SubmitField, DateField 
from flask_wtf import FlaskForm
from wtforms.validators import DataRequired, URL
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'A_CONFIGURER'  # Si j'ai bien compris, c'est utile quand je veux reset mes sessions. Cela répond à la partie "Authentification simple".

DATABASE = os.path.join(os.path.dirname(__file__), 'static', 'database', 'BDD_PP2I.db')

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db


def ajout_client(nom, prenom, email, age):
    db = get_db()
    curseur = db.cursor()
    res = curseur.execute("SELECT MAX(id) FROM clients").fetchone()
    id = res[0] if res[0] is not None else 0
    curseur.execute("INSERT INTO client (id, nom, prenom, email, age) VALUES (?, ?, ?, ?, ?)", (id + 1, nom, prenom, email, age))
    db.commit()
    db.close()


@app.route('/')
def main():
    return render_template('main.html') 

@app.route('/index')
def index():
    return render_template('index.html')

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



#Classe qui correspond au formulaire de creation de projet
class ProjetForm(FlaskForm):
    nomP = StringField("Nom du projet", validators=[DataRequired()])
    Status = SelectField("Donner le status du projet", choices = [('0',"en cours"), ('1',"termine")] ,validators=[DataRequired()])
    start_date = DateField('Start Date', format='%Y-%m-%d', validators=[DataRequired()])
    submit = SubmitField("Ajouter le projet")
#Classe qui correspond au formulaire de creation de projet

@app.route('/pc', methods=['GET','POST']) #pour project create
def CreationDeProjet():
    db = get_db()
    c = db.cursor()
    form = ProjetForm()

    if form.validate_on_submit():
        nom = form.nomP.data #data permet de recup la valeur qu'il y a dans le form 
        status = int(form.Status.data)
        startingdate  = form.start_date.data.strftime("%Y-%m-%d")
        c.execute("INSERT INTO Projet (NomProjet, Status, DateDeCreation) VALUES (?, ?, ?)",(nom, status, startingdate))
        #.execute fait la requete en question, ? c'est un champ reserve pour que ca utilise pas le mot nom mais bien la variable
        db.commit()
        return redirect(url_for("CreationDeProjet"))
    
    return  render_template('CreationDeProjet.html', form = form)


@app.route('/connexion', methods=['GET','POST'])
def connexion():
    return render_template('connexion.html')



if __name__ == '__main__':
    app.run(debug=True)

