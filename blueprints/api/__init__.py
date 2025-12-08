from flask import Blueprint, request
from blueprints.db import get_db


api = Blueprint('api', __name__, template_folder='templates')


@api.route('/api/projets', methods=['POST'])
def ApiCreationProjet():
    data = request.get_json()

    nom = data.get('nom')
    status = int(data.get('status'))
    start  = data.get('start_date')

    db = get_db()
    c = db.cursor()
    c.execute("INSERT INTO Projet (NomProjet, Status, DateDeCreation) VALUES (?, ?, ?)",(nom, status, start))
    db.commit()

    return {'message': 'Projet ajouté avec succès'}, 201
    #201 c'est le code html qui dit que c'est cree