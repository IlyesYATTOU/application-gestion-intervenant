from flask import Blueprint, render_template, send_file, redirect, jsonify, request, flash, url_for
from datetime import datetime
from blueprints.api import ApiUpload, ApiExport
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
        SELECT DateInteraction, DateDeCreation, DerniereModification, Description, TypeInteraction, IdInteraction FROM Interactions
        WHERE IdClient = ?
        ORDER BY DateInteraction DESC
    """, (IdClient,))
    interactions_list = curseur.fetchall()
    
    db.commit()
    db.close()
    return render_template('/historique_client.html', client=clients_list[0], interactions=interactions_list)

@client.route('/ajout_interaction/<int:IdClient>', methods=['POST']) # Formulaire d'ajout d'une interaction associée à un client spécifique
def ajout_interaction(IdClient):
        date_interaction = request.form.get('date_interaction')
        description = request.form.get('description')
        type_interaction = request.form.get('type_interaction')
        
        db = get_db()
        curseur = db.cursor()
        
        res = curseur.execute("SELECT MAX(IdInteraction) FROM Interactions").fetchone()
        id_interaction = res[0] if res[0] is not None else 0
        
        curseur.execute("""
            INSERT INTO Interactions (IdInteraction, IdClient, DateInteraction, DateDeCreation, DerniereModification, Description, TypeInteraction)
            VALUES (?, ?, ?, DATE('now'), DATE('now'), ?, ?)
        """, (id_interaction + 1, IdClient, date_interaction, description, type_interaction))
        
        db.commit()
        db.close()
        
        return redirect(url_for('client.historique_client', IdClient=IdClient))

@client.route('/ajout_interaction/<int:IdClient>', methods=['GET']) # Ouvre le formulaire d'ajout d'interaction
def afficher_ajout_interaction(IdClient):
    return render_template('ajout_interaction.html', IdClient=IdClient)

@client.route('/modification_interaction/<int:IdInteraction>', methods=['GET']) # Ouvre le formulaire d'édition d'interaction
def modification_interaction(IdInteraction):
    db = get_db()
    curseur = db.cursor()
    
    curseur.execute("""
        SELECT IdInteraction, IdClient, DateInteraction, Description, TypeInteraction FROM Interactions
        WHERE IdInteraction = ?
    """, (IdInteraction,))
    interaction = curseur.fetchone()
    
    db.commit()
    db.close()
    
    return render_template('modification_interaction.html', interaction=interaction)

@client.route('/modification_interaction/<int:IdInteraction>', methods=['POST']) # Soumet les modifications de l'interaction
def soumettre_modification_interaction(IdInteraction):
    date_interaction = request.form.get('date_interaction')
    description = request.form.get('description')
    type_interaction = request.form.get('type_interaction')
    
    db = get_db()
    curseur = db.cursor()
    
    curseur.execute("""
        UPDATE Interactions
        SET DateInteraction = ?, Description = ?, TypeInteraction = ?, DerniereModification = DATE('now')
        WHERE IdInteraction = ?
    """, (date_interaction, description, type_interaction, IdInteraction))
    
    db.commit()
    db.close()
    
    # Récupérer l'IdClient pour rediriger vers l'historique du client
    db = get_db()
    curseur = db.cursor()
    curseur.execute("SELECT IdClient FROM Interactions WHERE IdInteraction = ?", (IdInteraction,))
    IdClient = curseur.fetchone()[0]
    db.close()
    
    return redirect(url_for('client.historique_client', IdClient=IdClient))

@client.route('/suppression_interaction/<int:IdClient>', methods=['GET']) # Confirme la suppression d'une interaction
def suppression_interaction(IdClient):
    db = get_db()
    curseur = db.cursor()
    curseur.execute("SELECT DateInteraction, DateDeCreation, DerniereModification, Description, TypeInteraction, IdInteraction FROM Interactions WHERE IdClient = ?", (IdClient,))
    interactions = curseur.fetchall()
    db.close()
    return render_template('suppression_interaction.html', IdClient=IdClient, interactions=interactions)

@client.route('/suppression_interaction/<int:IdClient>', methods=['POST']) # Supprime une interaction
def suppression_interaction_post(IdClient):
    IdInteraction = request.form.get('IdInteraction')
    
    db = get_db()
    curseur = db.cursor()
    
    curseur.execute("DELETE FROM Interactions WHERE IdInteraction = ?", (IdInteraction,))
    
    db.commit()
    db.close()
    
    return redirect(url_for('client.historique_client', IdClient=IdClient))

@client.route('/file_upload', methods=['GET', 'POST'])
def file_upload():
    file = request.files.get("file")

    if not file:
        if request.method == 'POST':
            data = jsonify({"success": False, "message": "Aucun fichier fourni"}), 400
            flash(data[0].get_json().get("message", "Erreur"), "error")
    else:
        data = ApiUpload(file)[0].get_json()

        if data.get("success"):
            flash(data.get("message", "Succès"), "success")
        else:
            flash(data.get("message", "Erreur"), "error")

    return render_template('upload.html') 

@client.route('/file_import', methods=['GET'])  
def file_import():
    ApiExport()
    date = datetime.today().strftime('%Y-%m-%d')
    return send_file('client.csv', as_attachment=True, download_name=f"Clients_{date}.csv", mimetype='text/csv')
