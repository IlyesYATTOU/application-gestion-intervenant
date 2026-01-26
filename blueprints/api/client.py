from flask import Blueprint, request, jsonify
from blueprints.db import get_db
import csv
from io import TextIOWrapper
from flask_login import login_required
from flask_limiter import Limiter


ClientApi = Blueprint("ClientApi", __name__,url_prefix="/api/client")


@ClientApi.route('/get', methods=['GET'])
def ApiRecuperationClients():
    
    try:
        db = get_db()
        curseur = db.cursor()
        curseur.execute("SELECT IdClient, NomClient, EmailClient, SecteurClient, DerniereModification FROM Client ORDER BY NomClient")
        clients = curseur.fetchall()
        data = [{
            'IdClient': client[0],
            'NomClient': client[1],
            'EmailClient': client[2],
            'SecteurClient': client[3],
            'DerniereModification': client[4]} 
            for client in clients]

    except Exception as e:
        return jsonify({'erreur base de donnees': str(e)}), 500
    
    finally:
        curseur.close()
    return jsonify(data), 200

@ClientApi.route('/create', methods=['POST'])
def ApiCreationClient():
    donnees = request.get_json()
    NomClient = donnees.get('NomClient')
    EmailClient = donnees.get('EmailClient')
    SecteurClient = donnees.get('SecteurClient')

    try:
        db = get_db()
        curseur = db.cursor()
        curseur.execute("INSERT INTO Client (NomClient, EmailClient, SecteurClient) VALUES (?, ?, ?)", (NomClient, EmailClient, SecteurClient))
        db.commit()
    except Exception as e:
        return jsonify({'erreur base de donnees': str(e)}), 500
    finally:
        curseur.close()
    return jsonify({'message': 'Client cree avec succes'}), 201


@ClientApi.route('/delete/<int:IdClient>', methods=['DELETE'])
def ApiSuppressionClient(IdClient):
    
    try:
        db = get_db()
        curseur = db.cursor()
        curseur.execute("DELETE FROM Client WHERE IdClient = ?", (IdClient,))
        db.commit()
    except Exception as e:
        return jsonify({'erreur base de donnees': str(e)}), 500
    finally:
        curseur.close()
    return jsonify({'message': 'Client supprime avec succes'}), 200

@ClientApi.route('/modifier/<int:IdClient>', methods=['PUT'])
def ApiModificationClient(IdClient):
    donnees = request.get_json()
    if not donnees:
        return jsonify({'erreur': 'JSON manquant ou mal formé'}), 400   

    else :
        NomClient = donnees.get('NomClient')
        EmailClient = donnees.get('EmailClient')
        SecteurClient = donnees.get('SecteurClient')

        try:
            db = get_db()
            curseur = db.cursor()
            curseur.execute("""
                UPDATE Client 
                SET NomClient = ?, EmailClient = ?, SecteurClient = ?, DerniereModification = CURRENT_TIMESTAMP
                WHERE IdClient = ?
            """, (NomClient, EmailClient, SecteurClient, IdClient))
            db.commit()
        except Exception as e:
            return jsonify({'erreur base de donnees': str(e)}), 500
        finally:
            curseur.close()
        return jsonify({'message': 'Client modifie avec succes'}), 200


@ClientApi.route('/get/<int:IdClient>', methods=['GET'])
def ApiRecuperationDetailClient(IdClient):
    try:
        db = get_db()
        curseur = db.cursor()
        curseur.execute("SELECT IdClient, NomClient, EmailClient, SecteurClient FROM Client WHERE IdClient = ?", (IdClient,))
        client = curseur.fetchone()
        if client:
            data = {'IdClient': client[0], 'NomClient': client[1], 'EmailClient': client[2], 'SecteurClient': client[3]}
        else:
            return jsonify({'message': 'Client non trouve'}), 404
    except Exception as e:
        return jsonify({'erreur base de donnees': str(e)}), 500
    finally:
        curseur.close()
    return jsonify(data), 200

@ClientApi.route('/api/upload', methods=['POST'])
def ApiUpload(file):

    try:
        file.stream.seek(0)
        wrapper = TextIOWrapper(file.stream, encoding="utf-8", newline="")
        csv.Sniffer().sniff(wrapper.read(2048))
        # IMPORTANT
        file.stream.seek(0)
        message = ApiInsertCSV(file.stream)
        return message
    except Exception as e:
        return jsonify({"error": True, "message": str(e)}), 400
        
def ApiInsertCSV(file):
    headers = ["nomclient", "emailclient", "secteurclient"]
    delimiter = ";"
    db = get_db()
    c = db.cursor()
    try:
        wrapper = TextIOWrapper(file, encoding="utf-8", newline="")
        reader = csv.DictReader(wrapper, delimiter=delimiter)
        reader.fieldnames = [h.strip().lstrip("\ufeff").lower() for h in reader.fieldnames] 
        if reader.fieldnames != headers:
            raise ValueError(f"Entêtes invalides : {reader.fieldnames}")
        c.execute("SELECT EmailClient,NomClient FROM Client")
        existing_emails = [row[0].lower() for row in c.fetchall() if row[0]]
        existing_name= [row[1].lower() for row in c.fetchall() if row[1]]
        print(existing_emails, existing_name)
        for line_num, row in enumerate(reader, start=2):
            print(row)
            nom = row["nomclient"].strip().lower()
            email = row["emailclient"].strip().lower()
            secteur = row["secteurclient"].strip().lower()
            if email in existing_emails or nom in existing_name:
                continue
            c.execute("INSERT INTO Client (NomClient, EmailClient, SecteurClient) VALUES (?, ?, ?)",(nom, email, secteur))
            existing_emails.append(email)
            existing_name.append(nom)
        db.commit()
        c.close()
        return jsonify({"success": True, "message": "Import réussi"}), 201
    except Exception as e:
        db.rollback()
        return jsonify({"error":True,"message": str(e)}), 400
    
def ApiExport():
    db = get_db()
    c = db.cursor()
    c.execute("SELECT NomClient, EmailClient, SecteurClient FROM Client")
    rows = c.fetchall()
    with open('client.csv','w',newline='', encoding="utf-8") as f:
        writer=csv.writer(f, delimiter=';')
        writer.writerow([i[0] for i in c.description])
        writer.writerows(rows)
    c.close()
    return jsonify({'success':True}),201
