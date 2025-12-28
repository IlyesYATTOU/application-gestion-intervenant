from flask import Blueprint 
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

client = Blueprint('client', __name__, template_folder='templates')

def get_db(): # Récupère la base de données
    db = sqlite3.connect('static/database/BDD_PP2I.db')
    return db 

def ajout_client(nom, email, secteur): # Récupère les données de la db à la fin du formulaire
    db = get_db()
    curseur = db.cursor()
    res = curseur.execute("SELECT MAX(IdClient) FROM Client").fetchone()
    id = res[0] if res[0] is not None else 0
    curseur.execute("INSERT INTO Client (IdClient, NomClient, EmailClient, SecteurClient) VALUES (?, ?, ?, ?)", (id + 1, nom, email, secteur))
    db.commit()
    db.close()

@client.route('/client_form.html') # Affiche la page de création de clients
def client_form():
    return render_template('client_form.html')

@client.route('/clients.html') # Affiche la liste de clients
def clients():
    db = get_db()
    curseur = db.cursor()
    curseur.execute("SELECT IdClient, NomClient, EmailClient, SecteurClient FROM Client")
    clients_list = curseur.fetchall() # Crée une liste qui contient toutes les infos
    db.commit()
    db.close()
    return render_template('/clients.html', clients=clients_list)

@client.route('/delete_clients', methods=['POST']) # Supprime la liste des clients
def delete_clients():
    db = get_db()
    curseur = db.cursor()
    curseur.execute("DELETE FROM Client")
    db.commit()
    db.close()
    flash("Tous les clients ont été supprimés !", 'info')
    return redirect(url_for('index'))

@client.route('/submit_client', methods=['POST']) # Récupère les données du formulaire puis les envoie dans la db
def submit_client():
    nom = request.form.get('nom')
    email = request.form.get('email')
    secteur = request.form.get('secteur')
    action = request.form.get('action')

    if action == 'formulaire': # Si le formulaire est soumis
        ajout_client(nom, email, secteur)
        return redirect(url_for('home.accueil'))
    
@client.route('/historique/<int:IdClient>') # Affiche l'historique des clients
def historique_client(IdClient):
    db = get_db()
    curseur = db.cursor()
    
    # Récupère les infos du client
    curseur.execute("SELECT IdClient, NomClient, EmailClient, SecteurClient FROM Client WHERE IdClient = ?", (IdClient,))
    clients_list = curseur.fetchall()
    
    # Récupère les interactions textuelles du client
    curseur.execute("""
        SELECT DateInteraction, DateDeCreation, DerniereModification, Description, TypeInteraction FROM Interactions
        WHERE IdClient = ?
        ORDER BY DateInteraction DESC
    """, (IdClient,))
    interactions_list = curseur.fetchall()
    
    db.commit()
    db.close()
    return render_template('/historique_client.html', client=clients_list[0], interactions=interactions_list)