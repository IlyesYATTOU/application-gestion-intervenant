from flask import Blueprint, jsonify, request
from blueprints.db import get_db


api = Blueprint('api', __name__, template_folder='templates')


@api.route('/api/projets', methods=['POST'])
def ApiCreationProjet():
    data = request.get_json() #recupere les donne en json 

    nom = data.get('nom')
    nom_commanditaire = data.get('nomCommanditaire')
    status = int(data.get('status'))
    start  = data.get('start_date')

    db = get_db()
    c = db.cursor()
    c.execute("INSERT INTO Projet (NomProjet, Status, DateDeCreation, Commenditaire) VALUES (?, ?, ?, ?)",(nom, status, start, nom_commanditaire))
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