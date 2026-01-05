from flask import Blueprint 
from flask import Flask, render_template, request, redirect, url_for, session, flash
import requests
from blueprints.db import get_db
from blueprints.api.client import ApiUpload, ApiExport
from flask import send_file, jsonify
from datetime import datetime


client = Blueprint('client', __name__, template_folder='templates')



@client.route('/GestionClients', methods=['GET'])
def GestionClients():
    return render_template('GestionClients.html')

@client.route('/HistoriqueClient/<int:client_id>', methods=['GET'])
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
    db.close()
    return render_template('/historique_client.html', client=clients_list[0], interactions=interactions_list)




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
