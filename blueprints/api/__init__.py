import csv
from io import TextIOWrapper
from flask import Blueprint, jsonify, request
from blueprints.db import get_db


api = Blueprint('api', __name__, template_folder='templates')


@api.route('/api/projets', methods=['POST'])
def ApiCreationProjet():
    data = request.get_json() #recupere les donne en json 

    nom = data.get('nom')
    status = int(data.get('status'))
    start  = data.get('start_date')

    db = get_db()
    c = db.cursor()
    c.execute("INSERT INTO Projet (NomProjet, Status, DateDeCreation) VALUES (?, ?, ?)",(nom, status, start))
    db.commit()
    return {'message': 'Projet ajouté avec succès'}, 201
    #201 c'est le code html qui dit que c'est cree


@api.route('/api/clients', methods=['GET'])
def ApiRecuperationClientProjetAvancement():


    db = get_db()
    c = db.cursor() #cf web 
    c.execute("SELECT c.NomClient, p.NomProjet, SUM(k.StatusJalons)*1.0/COUNT(k.IdJalons) FROM Client AS c JOIN Projet AS p ON p.IdClient = c.IdClient JOIN Kanban AS k ON k.IdProjet = p.IdProjet GROUP BY p.IdProjet, c.NomClient, p.NomProjet;")

    data = c.fetchall() #recupere les lignes de la commande sql dans c 
    db.commit() #commmit ca enregistre les changements dans la bdd (useless ici mais je prends l'habitude)
    return jsonify(data)  #200 c ok (jsonify fait ce que tu penses) (je dois remettre le 200 quand j'aurais deja fait marche sans) 

    #btw ici ca me retourne une liste de liste du genre : 
    #[ 
    #    ['nom' 'prenom' 'commanditaire'],
    #]


@api.route('/api/upload', methods=['POST'])
def ApiUpload(file):
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "Aucun fichier"}), 400
    try:
        file.stream.seek(0)
        wrapper = TextIOWrapper(file.stream, encoding="utf-8", newline="")
        csv.Sniffer().sniff(wrapper.read(2048))
        # IMPORTANT
        file.stream.seek(0)
        message = ApiInsertCSV(file.stream)
        return message
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    
def ApiInsertCSV(file):
    headers = ["nom", "prenom", "email", "secteur"]
    delimiter = ";"
    db = get_db()
    c = db.cursor()
    try:
        wrapper = TextIOWrapper(file, encoding="utf-8", newline="")
        reader = csv.DictReader(wrapper, delimiter=delimiter)
        reader.fieldnames = [h.strip().lstrip("\ufeff").lower() for h in reader.fieldnames] 
        if reader.fieldnames != headers:
            raise ValueError(f"Entêtes invalides : {reader.fieldnames}")
        c.execute("SELECT EmailClient FROM Client")
        existing_emails = {row[0].lower() for row in c.fetchall()}
        for line_num, row in enumerate(reader, start=2):
            nom = row["nom"].strip().lower()
            prenom = row["prenom"].strip().lower()
            email = row["email"].strip().lower()
            secteur = row["secteur"].strip().lower()
            if email in existing_emails:
                continue
            c.execute(
                """
                INSERT INTO Client (NomClient, PrenomClient, EmailClient, SecteurClient)
                VALUES (?, ?, ?, ?)
                """,
                (nom, prenom, email, secteur)
            )
            existing_emails.add(email)
        db.commit()
        c.close()
        return jsonify({"success": True}), 201
    except Exception as e:
        db.rollback()
        return jsonify({"error": str(e)}), 400
    
def ApiExport():
    db = get_db()
    c = db.cursor()
    c.execute("SELECT NomClient, PrenomClient, EmailClient, SecteurClient FROM Client")
    rows = c.fetchall()
    with open('client.csv','w',newline='', encoding="utf-8") as f:
        writer=csv.writer(f, delimiter=';')
        writer.writerow([i[0] for i in c.description])
        writer.writerows(rows)
    c.close()
    return jsonify({'success':True}),201