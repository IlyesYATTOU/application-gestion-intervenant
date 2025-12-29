from flask import Blueprint, request, jsonify
from blueprints.db import get_db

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