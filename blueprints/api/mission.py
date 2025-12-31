from flask import Blueprint, jsonify, request
from blueprints import api
from blueprints.db import get_db
from flask_login import login_required
from flask_limiter import Limiter

MissionApi = Blueprint("MissionApi", __name__,url_prefix="/api/mission")




@MissionApi.route('/Mission/<int:IdMission>', methods=['GET']) #Recupere les infos sur une mission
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
@MissionApi.route('/get', methods=['GET'])
def ApiRecuperationListeMission():
    try:
        db = get_db()
        c = db.cursor()
        c.execute("""
                SELECT
                    m.IdMission,
                    m.TitreMission,
                    m.DescriptionMission,
                    m.ChargeHoraire,
                    m.Deadline,
                    c.NomClient
                FROM Mission m
                JOIN Client c ON c.IdClient = m.IdClient
                ORDER BY m.IdMission DESC
            """)
        
        data = c.fetchall()
        mission=[]
        for ligne in data:
            idmission=ligne[0]
            c.execute("""
                SELECT
                    comp.Nom,
                    cr.Note
                FROM CompetencesRequises cr
                JOIN Competences comp ON cr.IdCompetence = comp.IdCompetence
                WHERE cr.IdMission = ?
            """, (idmission,))
            competences =[{'nom': competence[0], 'note': competence[1]} for competence in c.fetchall()]

            mission.append({
                'IdMission': ligne[0],
                'TitreMission': ligne[1],
                'DescriptionMission': ligne[2],
                'ChargeHoraire': ligne[3],
                'Deadline': ligne[4],
                'NomClient': ligne[5],
                'Competences': competences
            })
    except Exception as e:
        return jsonify({'erreur base de donnees': str(e)}), 500
    finally:
        c.close()
    return jsonify(mission), 200





@MissionApi.route('/create', methods=['POST'])
@login_required
def ApiCreationMission():

    donnees = request.get_json()
    if not donnees:
        return jsonify({'erreur': 'JSON manquant ou invalide'}), 400

    try:
        db = get_db()
        curseur = db.cursor()


        curseur.execute("""
            INSERT INTO Mission
            (TitreMission, DescriptionMission, ChargeHoraire, Deadline, IdClient)
            VALUES (?, ?, ?, ?, ?)
        """, (
            donnees.get('TitreMission'),
            donnees.get('DescriptionMission'),
            donnees.get('ChargeHoraire'),
            donnees.get('Deadline'),
            donnees.get('IdClient')
        ))

        IdMission = curseur.lastrowid

        for comp in donnees.get('Competences', []):

            Nom = comp.get('Nom')
            Note = comp.get('Note', 0)

            #
            curseur.execute(
                "SELECT IdCompetence FROM Competences WHERE Nom = ?",
                (Nom,)
            )
            ligne = curseur.fetchone()

            if ligne:
                IdCompetence = ligne[0]
            else:
                curseur.execute(
                    "INSERT INTO Competences (Nom) VALUES (?)",
                    (Nom,)
                )
                IdCompetence = curseur.lastrowid


            curseur.execute("""
                INSERT INTO CompetencesRequises
                (IdMission, IdCompetence, Note)
                VALUES (?, ?, ?)
            """, (
                IdMission,
                IdCompetence,
                Note
            ))

        db.commit()

    except Exception as e:
        return jsonify({'erreur base de donnees': str(e)}), 500
    finally:
        curseur.close()

    return jsonify({'message': 'Mission créée avec succès'}), 201
