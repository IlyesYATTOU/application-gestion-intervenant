from flask import Blueprint, jsonify, request
from blueprints.db import get_db


api = Blueprint('api', __name__, template_folder='templates', url_prefix='/api')

@api.route('/projet/intervenant', methods=['POST'])
def ApiAjoutIntervenantProjet():
    data = request.get_json()

    db = get_db()
    c = db.cursor()
    c.execute(
        """
        INSERT INTO Intervention (IdProjet, IdIntervenant)
        VALUES (?, ?)
        """,
        (data['IdProjet'], data['IdIntervenant'])
    )
    db.commit()

    return {'message': 'Intervenant ajouté au projet'}, 201

@api.route('/projets', methods=['POST'])
def ApiCreationProjet():
    data = request.get_json() #recupere les donne en json 

    nom = data.get('nom')
    status = int(data.get('status'))
    start  = data.get('start_date')
    client_id = data.get('client_id')
    intervenants = data.get('intervenants')
    
    try:
        db = get_db()
        c = db.cursor()
        c.execute("INSERT INTO Projet (NomProjet, Status, DateDeCreation, IdClient) VALUES (?, ?, ?, ?)",(nom, status, start, client_id))
        
        projet_id = c.lastrowid
        
        if intervenants:
            for intervenant_id in intervenants:
                c.execute("INSERT INTO Intervention (IdProjet, IdIntervenant) VALUES (?, ?)", (projet_id, intervenant_id))
        
        db.commit()
        return {'message': 'Projet ajouté'}, 201
    

    except Exception as e:
        db.rollback()
        return {'erreur de base de donnees': str(e)}, 400
    
    #201 c'est le code html qui dit que c'est cree 
    #400 c'est qu'i ly a une erreur de requete 


@api.route('/projet', methods=['GET'])
def ApiRecuperationInfoProjet():
    db = get_db()
    c = db.cursor()
    c.execute("""
        SELECT 
        p.IdProjet,
        p.NomProjet,
        p.Status,
        p.DateDeCreation,
        COALESCE(c.NomClient, 'Pas de client'),
        CASE 
        WHEN COUNT(k.IdJalons) = 0 THEN 0 
        ELSE SUM(k.StatusJalons)*100.0/COUNT(k.IdJalons) 
        END,
        COALESCE(
        (SELECT
        GROUP_CONCAT(i.NomIntervenant || ' ' || i.PrenomIntervenant, ', ') 
        FROM Intervention inv 
        JOIN Intervenant i ON inv.IdIntervenant = i.IdIntervenant 
        WHERE inv.IdProjet = p.IdProjet),
        'Pas d''intervenant')
        FROM Projet p
        LEFT JOIN Client c ON p.IdClient = c.IdClient
        LEFT JOIN Kanban k ON p.IdProjet = k.IdProjet
        GROUP BY p.IdProjet
    """)
    data = c.fetchall()
    return jsonify(data), 200


@api.route('/projet/details/<int:IdProjet>', methods=['GET'])
def ApiRecuperationInfoProjetDetails(IdProjet):
    db = get_db()
    c = db.cursor()

    c.execute(
        """
        SELECT IdProjet, NomProjet, Status, DateDeCreation, IdClient
        FROM Projet
        WHERE IdProjet = ?
        """,
        (IdProjet,),
    )
    projet = c.fetchone()
    if projet is None:
        return jsonify([]), 404

    c.execute(
        """
        SELECT IdIntervenant
        FROM Intervention
        WHERE IdProjet = ?
        """,
        (IdProjet,),
    )
    intervenants = [row[0] for row in c.fetchall()]

    data = [projet[0], projet[1], projet[2], projet[3], projet[4], intervenants]
    return jsonify(data), 200


@api.route('/projet/modifier/<int:IdProjet>', methods=['PUT'])
def ApiModificationProjet(IdProjet):
    data = request.get_json()
    nom = data.get('nom')
    status = data.get('status')
    start = data.get('start_date')
    client_id = data.get('client_id')
    intervenants = data.get('intervenants')

    try:
        db = get_db()
        c = db.cursor()

        c.execute(
            """
            UPDATE Projet
            SET NomProjet = ?, Status = ?, DateDeCreation = ?, IdClient = ?
            WHERE IdProjet = ?
            """,
            (nom, int(status), start, int(client_id), IdProjet),
        )

        c.execute("DELETE FROM Intervention WHERE IdProjet = ?", (IdProjet,))
        for intervenant_id in intervenants:
            c.execute(
                "INSERT INTO Intervention (IdProjet, IdIntervenant) VALUES (?, ?)",
                (IdProjet, int(intervenant_id)),
            )

        db.commit()
        return {'message': 'Projet modifié'}, 200

    except Exception as e:
        db.rollback()
        return {'erreur bdd': str(e)}, 400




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
            FROM Client AS c LEFT JOIN Projet AS p ON p.IdClient = c.IdClient 
            LEFT JOIN Kanban AS k ON k.IdProjet = p.IdProjet 
            GROUP BY p.IdProjet, c.NomClient, p.NomProjet
              """)

    data = c.fetchall() #recupere les lignes de la commande sql dans c 
    db.commit() #commmit ca enregistre les changements dans la bdd (useless ici mais je prends l'habitude)
    return jsonify(data), 200  #200 c ok (jsonify fait ce que tu penses) (je dois remettre le 200 quand j'aurais deja fait marche sans) 

    #btw ici ca me retourne une liste de liste du genre : 
    #[ 
    #    ['nom' 'prenom' 'avancee'],
    #]

@api.route('/clientsliste', methods=['GET'])
def ApiRecuperationClients():
    db = get_db()
    c = db.cursor()
    c.execute("""
              SELECT IdClient, NomClient
              FROM Client
              """)
    data = c.fetchall()
    db.commit()
    return jsonify(data), 200

@api.route('/mission', methods=['GET'])
def ApiRecuperationListeMission():
    db = get_db()
    c = db.cursor()
    c.execute("""
              SELECT IdMission, TitreMission
              FROM Mission
              """)
    data = c.fetchall()
    db.commit()
    return jsonify(data), 200
    
    
@api.route('/competences', methods=['GET'])
def ApiRecuperationCompetences(): #Recupere les competences dispo dans la bdd 
    db = get_db()
    c = db.cursor() 
    c.execute("""
              SELECT Nom 
              FROM Competences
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
        c.execute("INSERT INTO Competences (Nom) VALUES (?)",(nom,))
        db.commit()
        return {'message': 'Competence ajoutée'}, 201
    

    except Exception as e:
        db.rollback()
        return {'erreur de base de donnees': str(e)}, 400




#       donnees = {
#           'Titre': form.Titre.data,
#           'Deadline': form.Deadline.data.strftime('%Y-%m-%d'),
#           'competences': [comp for comp in form.CompetencesRequises.data],
#        }

@api.route('/Mission', methods=['POST'])
def ApiCreationMission():
    data = request.get_json() #recupere les donne en json 

    Titre = data.get('Titre')
    Description = data.get('Description')
    Deadline = (data.get('Deadline'))
    competences = data.get('competences')
    ChargeHoraire = data.get('ChargeHoraire')
    IdClient = data.get('IdClient')
    
    try:
        db = get_db()
        c = db.cursor()
        
        c.execute(
            "INSERT INTO Mission (TitreMission, DescriptionMission, Deadline, ChargeHoraire, IdClient) VALUES (?, ?, ?, ?, ?)",
            (Titre, Description, Deadline, ChargeHoraire, IdClient),
        )
        IdMissionPython = c.lastrowid
        #lastrowid recup le dernier id inserer 
        for competence in competences:
            c.execute("SELECT IdCompetence FROM Competences WHERE Nom = ?", (competence['nom'],))
            IdCompetencesPython = c.fetchone()[0]
            c.execute("INSERT INTO CompetencesRequises (IdMission , IdCompetence, Note) VALUES (?, ?, ?)",
                      (IdMissionPython, IdCompetencesPython, competence['note']))
                      
        db.commit()
        return {'message': 'Mission ajoutée avec succès'}, 201
    

    except Exception as e:
        db.rollback()
        return {'erreur de base de donnees': str(e)}, 400
    

@api.route('/Mission/<int:IdMission>', methods=['GET']) #Recupere les infos sur une mission
def ApiRecuperationInfoSurMission(IdMission):
    db = get_db()
    c = db.cursor() 
    c.execute("""
        SELECT TitreMission, DescriptionMission, Deadline, ChargeHoraire, 
            Competences.IdCompetence, Note, Nom
        FROM Mission
        JOIN CompetencesRequises ON Mission.IdMission = CompetencesRequises.IdMission
        JOIN Competences ON CompetencesRequises.IdCompetence = Competences.IdCompetence
        WHERE Mission.IdMission = ?
    """, (IdMission,))
    data = c.fetchall()
    db.commit()
    return jsonify(data), 200
#FAIRE TRES ATTENTION LE FETCHALL RENVOIE PLUSIEURS FOIS LES MEME INFO QUAND IL Y A PLUSIEURS COMPETENCES
#DONC IL FAUT FAIRE ATTENTION A CETTE API

#Voici un exemple de l'output
#[
#    [
#        "Développement Application Mobile",
#        "Créer une application de suivi de projet sous React Native.",
#        "2026-03-01",
#        35,
#        6,
#        "8",
#        "React Native"
#    ],
#    [
#        "Développement Application Mobile",
#        "Créer une application de suivi de projet sous React Native.",
#        "2026-03-01",
#        35,
#        8,
#        "7",
#        "JavaScript"
#    ]
#]

@api.route('/Intervenants', methods=['GET'])
def ApiRecuperationIntervenants():
    db = get_db()
    c = db.cursor()

    c.execute("""
        SELECT i.IdIntervenant, i.NomIntervenant, i.PrenomIntervenant, i.TempsAConsacrer, i.EmailIntervenant,
               comp.Nom, ci.Note
        FROM Intervenant AS i
        LEFT JOIN CompetencesIntervenant AS ci ON i.IdIntervenant = ci.IdIntervenant
        LEFT JOIN Competences AS comp ON ci.IdCompetence = comp.IdCompetence
    """)
    data = c.fetchall()
    return jsonify(data), 200

@api.route('/intervenantsliste', methods=['GET'])
def ApiRecuperationListeIntervenants():
    db = get_db()
    c = db.cursor()
    c.execute("SELECT IdIntervenant, NomIntervenant, PrenomIntervenant FROM Intervenant")
    data = c.fetchall()
    return jsonify(data), 200


@api.route('/projet/<int:IdProjet>', methods=['DELETE'])
def ApiSuppressionProjet(IdProjet):
    try:
        db = get_db()
        c = db.cursor()
        c.execute("DELETE FROM Projet WHERE IdProjet = ?", (IdProjet,))
        db.commit()
        return {'message': 'Projet supprimé'}, 200
    except Exception as e:
        db.rollback()
        return {'erreur': str(e)}, 400