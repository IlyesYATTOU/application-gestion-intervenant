from flask import Blueprint 
from flask import Flask, render_template, request, redirect, url_for, session, flash
import requests
from blueprints.db import get_db
from blueprints.api.client import ApiUpload, ApiExport
from flask import send_file, jsonify
from datetime import datetime
from flask_login import login_required, current_user


client = Blueprint('client', __name__, template_folder='templates')


@client.route('/GestionClients', methods=['GET'])
@login_required
def GestionClients():
    return render_template('GestionClients.html')

@client.route('/HistoriqueClient/<int:client_id>', methods=['GET'])
@login_required
def HistoriqueClient(client_id):
    db = get_db()
    curseur = db.cursor()
    
    # Récupère les infos du client
    curseur.execute("SELECT IdClient, NomClient, EmailClient, SecteurClient FROM Client WHERE IdClient = ?", (client_id,))
    clients_list = curseur.fetchall()
    
    # Récupère les interactions textuelles du client
    curseur.execute("""
        SELECT DateInteraction, DateDeCreation, DerniereModification, Description, TypeInteraction, IdInteraction FROM Interactions
        WHERE IdClient = ?
        ORDER BY DateInteraction DESC
    """, (client_id,))
    interactions_list = curseur.fetchall()
    
    db.commit()
    curseur.close()
    return render_template('/historique_client.html', client=clients_list[0], interactions=interactions_list)

@client.route('/file_upload', methods=['GET', 'POST'])
@login_required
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
@login_required
def file_import():
    ApiExport()
    date = datetime.today().strftime('%Y-%m-%d')
    return send_file('client.csv', as_attachment=True, download_name=f"Clients_{date}.csv", mimetype='text/csv')

@client.route('/historique/<int:IdClient>') # Affiche l'historique des clients
@login_required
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
    curseur.close()
    return render_template('/historique_client.html', client=clients_list[0], interactions=interactions_list)

@client.route('/ajout_interaction/<int:IdClient>', methods=['POST']) # Formulaire d'ajout d'une interaction associée à un client spécifique
@login_required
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
        curseur.close()
        
        return redirect(url_for('client.historique_client', IdClient=IdClient))

@client.route('/ajout_interaction/<int:IdClient>', methods=['GET']) # Ouvre le formulaire d'ajout d'interaction
@login_required
def afficher_ajout_interaction(IdClient):
    return render_template('ajout_interaction.html', IdClient=IdClient)

@client.route('/modification_interaction/<int:IdInteraction>', methods=['GET']) # Ouvre le formulaire d'édition d'interaction
@login_required
def modification_interaction(IdInteraction):
    db = get_db()
    curseur = db.cursor()
    
    curseur.execute("""
        SELECT IdInteraction, IdClient, DateInteraction, Description, TypeInteraction FROM Interactions
        WHERE IdInteraction = ?
    """, (IdInteraction,))
    interaction = curseur.fetchone()
    
    db.commit()
    curseur.close()
    
    return render_template('modification_interaction.html', interaction=interaction)

@client.route('/modification_interaction/<int:IdInteraction>', methods=['POST']) # Soumet les modifications de l'interaction
@login_required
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

    curseur.execute("SELECT IdClient FROM Interactions WHERE IdInteraction = ?", (IdInteraction,))
    IdClient = curseur.fetchone()[0]
    curseur.close()
    
    return redirect(url_for('client.historique_client', IdClient=IdClient))

@client.route('/suppression_interaction/<int:IdClient>', methods=['GET']) # Confirme la suppression d'une interaction
@login_required
def suppression_interaction(IdClient):
    db = get_db()
    curseur = db.cursor()
    curseur.execute("SELECT DateInteraction, DateDeCreation, DerniereModification, Description, TypeInteraction, IdInteraction FROM Interactions WHERE IdClient = ?", (IdClient,))
    interactions = curseur.fetchall()
    curseur.close()
    return render_template('suppression_interaction.html', IdClient=IdClient, interactions=interactions)

@client.route('/suppression_interaction/<int:IdClient>', methods=['POST']) # Supprime une interaction
@login_required
def suppression_interaction_post(IdClient):
    IdInteraction = request.form.get('IdInteraction')
    
    db = get_db()
    curseur = db.cursor()
    
    curseur.execute("DELETE FROM Interactions WHERE IdInteraction = ?", (IdInteraction,))
    
    db.commit()
    curseur.close()
    
    return redirect(url_for('client.historique_client', IdClient=IdClient))
