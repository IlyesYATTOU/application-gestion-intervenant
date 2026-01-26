from flask import Blueprint, jsonify, request
from blueprints import api
from blueprints.db import get_db
from flask_login import login_required
from flask_limiter import Limiter

MissionApi = Blueprint("MissionApi", __name__,url_prefix="/api/mission")




@MissionApi.route('/get/<int:IdMission>', methods=['GET']) #Recupere les infos sur une mission
def ApiRecuperationInfoSurMission(IdMission):
    db = get_db()
    c = db.cursor()
    try:
        # Récupérer les infos de la mission
        c.execute("""
            SELECT m.TitreMission, m.DescriptionMission, m.Deadline, m.ChargeHoraire, m.DriveMission, COALESCE(c.NomClient, 'Pas de client associé') AS NomClient, m.IdClient
            FROM Mission m
            LEFT JOIN Client c ON m.IdClient = c.IdClient
            WHERE m.IdMission = ?
        """, (IdMission,))
        mission = c.fetchone()
        if not mission:
            return jsonify({'erreur': 'Mission non trouvée'}), 404

        mission_info = {
            'IdMission': IdMission,
            'TitreMission': mission[0],
            'DescriptionMission': mission[1],
            'Deadline': mission[2],
            'ChargeHoraire': mission[3],
            'DriveMission': mission[4],
            'NomClient': mission[5],
            'IdClient': mission[6],
            'Competences': []
        }

        # Récupérer les compétences séparément
        c.execute("""
            SELECT comp.IdCompetence, comp.Nom, cr.Note
            FROM CompetencesRequises cr
            LEFT JOIN Competences comp ON cr.IdCompetence = comp.IdCompetence
            WHERE cr.IdMission = ?
        """, (IdMission,))
        for comp in c.fetchall():
            mission_info['Competences'].append({
                'IdCompetence': comp[0],
                'nom': comp[1],
                'note': comp[2]
            })

    except Exception as e:
        return jsonify({'erreur base de donnees': str(e)}), 500
    finally:
        c.close()

    return jsonify(mission_info), 200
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
                    m.DriveMission,
                    COALESCE(c.NomClient, 'Pas de client associé') AS NomClient
                FROM Mission m
                LEFT JOIN Client c ON c.IdClient = m.IdClient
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
                LEFT JOIN Competences comp ON cr.IdCompetence = comp.IdCompetence
                WHERE cr.IdMission = ?
            """, (idmission,))
            competences =[{'nom': competence[0], 'note': competence[1]} for competence in c.fetchall()]

            mission.append({
                'IdMission': ligne[0],
                'TitreMission': ligne[1],
                'DescriptionMission': ligne[2],
                'ChargeHoraire': ligne[3],
                'Deadline': ligne[4],
                'DriveMission': ligne[5],
                'NomClient': ligne[6],
                'Competences': competences
            })
    except Exception as e:
        return jsonify({'erreur base de donnees': str(e)}), 500
    finally:
        c.close()
    return jsonify(mission), 200





@MissionApi.route('/create', methods=['POST'])

def ApiCreationMission():

    donnees = request.get_json()
    if not donnees:
        return jsonify({'erreur': 'JSON manquant ou invalide'}), 400

    try:
        db = get_db()
        curseur = db.cursor()


        curseur.execute("""
            INSERT INTO Mission
            (TitreMission, DescriptionMission, ChargeHoraire, Deadline, IdClient, DriveMission)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            donnees.get('TitreMission'),
            donnees.get('DescriptionMission'),
            donnees.get('ChargeHoraire'),
            donnees.get('Deadline'),
            donnees.get('IdClient'),
            donnees.get('DriveMission')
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


@MissionApi.route('/delete/<int:IdMission>', methods=['DELETE'])
def ApiSuppressionMission(IdMission):
    try:
        db = get_db()
        curseur = db.cursor()
    #je decide de pas supprimer les competences liees car elles peuvent etre utiles

        curseur.execute(
            "DELETE FROM Mission WHERE IdMission = ?",
            (IdMission,)
        )

        db.commit()

    except Exception as e:
        return jsonify({'erreur base de donnees': str(e)}), 500
    finally:
        curseur.close()

    return jsonify({'message': 'Mission supprimée avec succès'}), 200

@MissionApi.route('/modifier/<int:IdMission>', methods=['PUT'])
def ApiModificationMission(IdMission):
    donnees = request.get_json()
    if not donnees:
        return jsonify({'erreur': 'JSON manquant ou invalide'}), 400

    try:
        db = get_db()
        curseur = db.cursor()

        curseur.execute("""
            UPDATE Mission
            SET TitreMission = ?, DescriptionMission = ?, ChargeHoraire = ?, Deadline = ?, IdClient = ?, DriveMission = ?
            WHERE IdMission = ?
        """, (
            donnees.get('TitreMission'),
            donnees.get('DescriptionMission'),
            donnees.get('ChargeHoraire'),
            donnees.get('Deadline'),
            donnees.get('IdClient'),
            donnees.get('DriveMission'),
            IdMission
        ))

        # Supprimer les compétences existantes
        curseur.execute(
            "DELETE FROM CompetencesRequises WHERE IdMission = ?",
            (IdMission,)
        )

        # Ajouter les nouvelles compétences
        for comp in donnees.get('Competences', []):
            Nom = comp.get('Nom')
            Note = comp.get('Note', 0)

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

    return jsonify({'message': 'Mission modifiée avec succès'}), 200
