from flask import Blueprint, jsonify, request
from blueprints.db import get_db


api = Blueprint('api', __name__, template_folder='templates', url_prefix='/api')


@api.route('/projets', methods=['POST'])
def ApiCreationProjet():
    data = request.get_json() #recupere les donne en json 

    nom = data.get('nom')
    status = int(data.get('status'))
    start  = data.get('start_date')
    
    try:
        db = get_db()
        c = db.cursor()
        c.execute("INSERT INTO Projet (NomProjet, Status, DateDeCreation) VALUES (?, ?, ?)",(nom, status, start))
        db.commit()
        return {'message': 'Projet ajouté'}, 201
    

    except Exception as e:
        db.rollback()
        return {'erreur de base de donnees': str(e)}, 400
    
    #201 c'est le code html qui dit que c'est cree 
    #400 c'est qu'i ly a une erreur de requete 


@api.route('/clients', methods=['GET'])
def ApiRecuperationClientProjetAvancement():


    db = get_db()
    c = db.cursor() #cf web 
    c.execute("""SELECT
            c.NomClient,
            COALESCE(p.NomProjet, 'Pas de projet'),
            CASE 
            WHEN COUNT(k.IdJalons) = 0 THEN 0 
            ELSE SUM(k.StatusJalons)*100.0/COUNT(k.IdJalons) 
            END 
            FROM Client AS c LEFT JOIN Projet AS p ON p.IdClient = c.IdClient LEFT JOIN Kanban AS k ON k.IdProjet = p.IdProjet 
            GROUP BY p.IdProjet, c.NomClient, p.NomProjet
              """)

    data = c.fetchall() #recupere les lignes de la commande sql dans c 
    db.commit() #commmit ca enregistre les changements dans la bdd (useless ici mais je prends l'habitude)
    return jsonify(data), 200  #200 c ok (jsonify fait ce que tu penses) (je dois remettre le 200 quand j'aurais deja fait marche sans) 

    #btw ici ca me retourne une liste de liste du genre : 
    #[ 
    #    ['nom' 'prenom' 'commanditaire'],
    #]
    
@api.route('/clients', methods=['GET'])
def ApiRecuperationCompetences(): #Recupere les competences dispo dans la bdd 
    db = get_db()
    c = db.cursor() 
    c.execute("""SELECT
            Nom FROM Competence
              """)
    data = c.fetchall()
    db.commit()
    return jsonify(data), 200


@api.route('/competences', methods=['POST'])
def ApiCreationCompetence():
    data = request.get_json() 

    nom = data.get('nom')
    
    try:
        db = get_db()
        c = db.cursor()
        c.execute("INSERT INTO Competence (Nom) VALUES (?)",(nom))
        db.commit()
        return {'message': 'Competence ajoutée'}, 201
    

    except Exception as e:
        db.rollback()
        return {'erreur de base de donnees': str(e)}, 400




@api.route('/Mission', methods=['POST'])
def ApiCreationMission():
    data = request.get_json() #recupere les donne en json 

    nom = data.get('nom')
    status = int(data.get('status'))
    start  = data.get('start_date')
    
    try:
        db = get_db()
        c = db.cursor()
        c.execute("INSERT INTO Projet (NomProjet, Status, DateDeCreation) VALUES (?, ?, ?)",(nom, status, start))
        db.commit()
        return {'message': 'Projet ajouté'}, 201
    

    except Exception as e:
        db.rollback()
        return {'erreur de base de donnees': str(e)}, 400