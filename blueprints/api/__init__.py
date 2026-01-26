import csv
from io import TextIOWrapper
from flask import Blueprint, jsonify, request
from blueprints.db import get_db
from datetime import datetime
from flask_limiter import Limiter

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
    c.close()
    return {'message': 'Intervenant ajouté au projet'}, 201

@api.route('/projets', methods=['POST'])
def ApiCreationProjet():
    data = request.get_json() #recupere les donne en json 

    nom = data.get('nom')
    nom_commanditaire = data.get('nomCommanditaire')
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
        c.close()
        return {'message': 'Projet ajouté'}, 201
    

    except Exception as e:
        db.rollback()
        return {'erreur de base de donnees': str(e)}, 400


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
    c.close()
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
    c.close()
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
        c.close()
        return {'message': 'Projet modifié'}, 200

    except Exception as e:
        db.rollback()
        return {'erreur bdd': str(e)}, 400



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
    c.close()
    return jsonify(data), 200

@api.route('/intervenantsliste', methods=['GET'])
def ApiRecuperationListeIntervenants():
    db = get_db()
    c = db.cursor()
    c.execute("SELECT IdIntervenant, NomIntervenant, PrenomIntervenant FROM Intervenant")
    data = c.fetchall()
    c.close()
    return jsonify(data), 200



@api.route('/clients', methods=['GET'])
def ApiRecuperationClientProjetAvancement():


    db = get_db()
    c = db.cursor() #cf web 
    c.execute("""SELECT
            c.NomClient,
            COALESCE(p.NomProjet, 'Pas de projet'),
            CASE 
            WHEN COUNT(k.IdJalons) = 0 THEN 0 
            ELSE ROUND(SUM(k.StatusJalons)*100.0/COUNT(k.IdJalons), 1)
            END 
            FROM Client AS c LEFT JOIN Projet AS p ON p.IdClient = c.IdClient 
            LEFT JOIN Kanban AS k ON k.IdProjet = p.IdProjet 
            GROUP BY p.IdProjet, c.NomClient, p.NomProjet
              """)

    data = c.fetchall() #recupere les lignes de la commande sql dans c 
    db.commit() #commmit ca enregistre les changements dans la bdd (useless ici mais je prends l'habitude)
    c.close()
    return jsonify(data), 200  #200 c ok (jsonify fait ce que tu penses) (je dois remettre le 200 quand j'aurais deja fait marche sans) 

    #btw ici ca me retourne une liste de liste du genre : 
    #[ 
    #    ['nom' 'prenom' 'commanditaire'],
    #]


@api.route('/projets', methods=['GET'])
def ApiAfficherProjets():
    db = get_db()
    c = db.cursor()
    c.execute("""
        SELECT p.IdProjet, p.NomProjet, p.Status, p.IdClient, cl.NomClient, p.DateDeCreation
        FROM Projet p
        LEFT JOIN Client cl ON p.IdClient = cl.IdClient
        ORDER BY p.IdProjet DESC
    """)

    # On récupère aussi le nom du client pour afficher le bon commanditaire
    projets = c.fetchall()
    c.close()
    projets_list = []
    for projet in projets:
        projets_list.append({
            'IdProjet': projet[0],
            'NomProjet': projet[1],
            'Status': projet[2],
            'IdClient': projet[3],
            'NomClient': projet[4],
            'DateDeCreation': projet[5]
        })
        
    return jsonify(projets_list)


@api.route('/kanban/<int:id_projet>', methods=['GET'])
def ApiKanbanProjet(id_projet):
    db = get_db()
    c = db.cursor()
    
    # On cherche les informations importantes du projet
    c.execute("""
        SELECT p.IdProjet, p.NomProjet, p.Status, p.IdClient, cl.NomClient, p.DateDeCreation
        FROM Projet p
        LEFT JOIN Client cl ON p.IdClient = cl.IdClient
        WHERE p.IdProjet = ?
    """, (id_projet,))
    projet_info = c.fetchone()
    
    # On cherche les informations importantes des jalons du projet
    c.execute("""
        SELECT NomJalons, StatusJalons, DatePrevue, IdJalons
        FROM kanban
        WHERE IdProjet = ?
        ORDER BY StatusJalons ASC, DatePrevue ASC
    """, (id_projet,))
    jalons = c.fetchall()
    c.close()
    
    # On fait 3 listes différentes selon le statut
    jalons_par_statut = {
        'a_faire': [],
        'en_cours': [],
        'termine': []
    }
    
    for jalon in jalons:
        status_value = jalon[1]
        
        jalon_dict = {
            'NomJalons': jalon[0],
            'StatusJalons': status_value,
            'DatePrevue': jalon[2],
            'IdJalons': jalon[3]
        }
        
        if status_value == 0:
            jalons_par_statut['a_faire'].append(jalon_dict)
        elif 0 < status_value < 1:
            jalons_par_statut['en_cours'].append(jalon_dict)
        elif status_value == 1: 
            jalons_par_statut['termine'].append(jalon_dict)
    
    projet_dict = None
    if projet_info:
        projet_dict = {
            'IdProjet': projet_info[0],
            'NomProjet': projet_info[1],
            'Status': projet_info[2],
            'IdClient': projet_info[3],
            'NomClient': projet_info[4],
            'DateDeCreation': projet_info[5]
        }
    
    return jsonify({'projet': projet_dict, 'jalons': jalons_par_statut}), 200


@api.route('/jalon/<int:id_jalon>', methods=['GET'])
def ApiGetJalon(id_jalon):
    db = get_db()
    c = db.cursor()
    c.execute("SELECT IdJalons, NomJalons, StatusJalons, DatePrevue, IdProjet FROM kanban WHERE IdJalons = ?", (id_jalon,))
    jalon = c.fetchone()
    c.close()
    
    if jalon:
        jalon_dict = {
            'IdJalons': jalon[0],
            'NomJalons': jalon[1],
            'StatusJalons': jalon[2],
            'DatePrevue': jalon[3],
            'IdProjet': jalon[4]
        }
        return jsonify(jalon_dict), 200
    else:
        return {'erreur': 'Jalon non trouvé'}, 404


@api.route('/jalon/edit/<int:id_jalon>', methods=['POST'])
def ApiModifierJalon(id_jalon):
    data = request.get_json()
    nom = data.get('nom')
    status = data.get('status')
    date = data.get('date')
    
    if status == '0':
        status_jalons = 0.0
    elif status == '1':
        status_jalons = 1.0
    elif status == 'en_cours':
        avancement_pct = data.get('avancement')
        if avancement_pct:
            status_jalons = int(avancement_pct) / 100.0
        else:
            status_jalons = 0.5
    else:
        status_jalons = 0.0
    
    try:
        db = get_db()
        c = db.cursor()
        c.execute("""
            UPDATE kanban
            SET NomJalons = ?, StatusJalons = ?, DatePrevue = ?
            WHERE IdJalons = ?
        """, (nom, status_jalons, date, id_jalon))
        db.commit()
        
        c.execute("SELECT IdProjet FROM kanban WHERE IdJalons = ?", (id_jalon,))
        projet_id = c.fetchone()[0]
        c.close()
        
        return {'message': 'Jalon modifié', 'IdProjet': projet_id}, 200
    except Exception as e:
        db.rollback()
        return {'erreur de base de donnees': str(e)}, 400


@api.route('/jalon/delete/<int:id_jalon>', methods=['DELETE'])
def ApiSupprimerJalon(id_jalon):
    try:
        db = get_db()
        c = db.cursor()
        
        c.execute("SELECT IdProjet FROM kanban WHERE IdJalons = ?", (id_jalon,))
        result = c.fetchone()
        projet_id = result[0] if result else None
        
        c.execute("DELETE FROM kanban WHERE IdJalons = ?", (id_jalon,))
        db.commit()
        c.close()
        
        if projet_id:
            return {'message': 'Jalon supprimé', 'IdProjet': projet_id}, 200
        else:
            return {'erreur': 'Jalon non trouvé'}, 404
    except Exception as e:
        db.rollback()
        return {'erreur de base de donnees': str(e)}, 400


@api.route('/jalon/create/<int:id_projet>', methods=['POST'])
def ApiCreerJalon(id_projet):
    data = request.get_json()
    nom = data.get('nom')
    date = data.get('date')
    status = data.get('status')
    
    if status == '0':
        status_jalons = 0.0
    elif status == '1':
        status_jalons = 1.0
    elif status == 'en_cours':
        avancement_pct = data.get('avancement')
        if avancement_pct:
            status_jalons = int(avancement_pct) / 100.0
        else:
            status_jalons = 0.5
    else:
        status_jalons = 0.0
    
    try:
        db = get_db()
        c = db.cursor()
        c.execute("""
            INSERT INTO kanban (NomJalons, StatusJalons, DatePrevue, IdProjet)
            VALUES (?, ?, ?, ?)
        """, (nom, status_jalons, date, id_projet))
        db.commit()
        c.close()
        
        return {'message': 'Jalon créé', 'IdProjet': id_projet}, 201
    except Exception as e:
        db.rollback()
        return {'erreur de base de donnees': str(e)}, 400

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
    
    c.close()
    return jsonify(data), 200

@api.route('/Intervenants/get', methods=['GET'])
def ApiGetIntervenants():
    try:
        db = get_db()
        c = db.cursor()
        c.execute("SELECT IdIntervenant, NomIntervenant FROM Intervenant")
        intervenants = c.fetchall()
        data = [{
                'IdIntervenant': intervenant[0],
                'NomIntervenant': intervenant[1]} 
                for intervenant in intervenants]
    except Exception as e:
        return jsonify({'erreur base de donnees': str(e)}), 500
    finally:
        c.close()
    return jsonify(data), 200

@api.route('/Intervenant/delete/<int:IdIntervenant>', methods=['DELETE'])
def ApiSuppressionIntervenant(IdIntervenant):
    try:
        db = get_db()
        c = db.cursor()
        c.execute("DELETE FROM Intervenant WHERE IdIntervenant = ?", (IdIntervenant,))
        db.commit()
        c.close()
        return {'message': 'Intervenant supprimé'}, 200
    except Exception as e:
        db.rollback()
        return {'erreur': str(e)}, 400

"""Profil intervenant"""

#afficher le profil (info)
@api.route('/Intervenants/<int:IdIntervenant>', methods=['GET'])
def infoIntervenant(IdIntervenant):
    db = get_db()
    c = db.cursor()
    c.execute("""
        SELECT NomIntervenant, PrenomIntervenant, TempsAConsacrer, EmailIntervenant, LienDrive
        FROM Intervenant
        WHERE IdIntervenant = ?
        """, (IdIntervenant,))
    data = c.fetchone()
    c.close()
    return jsonify(data), 200

@api.route('/historique_mission', methods=['GET'])
def ApiHistoriqueMission():
    db = get_db()
    c = db.cursor()
    date = datetime.today().strftime('%Y-%m-%d')
    c.execute('''SELECT M.TitreMission, M.DescriptionMission, M.ChargeHoraire, M.Deadline, M.DateDeCreation, M.DerniereModification, 
              M.DriveMission, C.EmailClient FROM Mission AS M LEFT JOIN Client AS C ON C.IdClient=M.IdClient WHERE M.Deadline < ?''', (date,))
    rows = c.fetchall() 
    columns = [col[0] for col in c.description] if c.description else []
    historique =[dict(zip(columns,row)) for row in rows]
    c.close()
    return jsonify(historique),200


@api.route('/competences/<int:id>', methods=['GET']) #competences d'un intervenant
def getcompetences(id):
    db = get_db()
    c = db.cursor()
    c.execute("""
              SELECT Competences.Nom, CompetencesIntervenant.Note, Competences.IdCompetence
              FROM Competences
              LEFT JOIN CompetencesIntervenant 
              ON Competences.IdCompetence = CompetencesIntervenant.IdCompetence
              WHERE IdIntervenant = ?
              """, (id,))
    data = c.fetchall()
    c.close()
    return (jsonify(data), 200)


#modifier le profil intervenant
@api.route('/profil_intervenant/modifier/<int:IdIntervenant>', methods=['PUT'])
def ModifProfilIntervenant(IdIntervenant):

    data = request.get_json()

    if not data:
        return ({'erreur': 'JSON requis'}, 400)
    
    nom = data.get('nom')
    prenom = data.get('prenom')
    email = data.get('email')
    temps = data.get('temps')
    lien = data.get('lien')

    try:
        db = get_db()
        c = db.cursor()

        c.execute(
            """
            UPDATE Intervenant  
            SET NomIntervenant = ?, PrenomIntervenant = ?, EmailIntervenant = ?, TempsAConsacrer = ?, LienDrive = ?
            WHERE IdIntervenant = ?
            """,
            (nom, prenom, email, temps, lien, int(IdIntervenant)),)

        db.commit()
        c.close()
        return ({'message': 'Profil modifié'}, 200)

    except Exception as e:
        db.rollback()
        return ({'erreur bdd': str(e)}, 400)


#modifier les competences

@api.route('/listcompetences', methods=['GET']) #liste de toutes les competences 
def list_competences():
    db = get_db()
    c = db.cursor()
    c.execute("SELECT IdCompetence, Nom FROM Competences")
    data = c.fetchall()
    c.close()
    return (jsonify(data), 200)


@api.route('/ajoutcompetence', methods=['POST'])  #ajout d'une competence a un intervenant
def AjoutCompetenceIntervenant(): 
    data = request.get_json()
    IdIntervenant = data.get('IdIntervenant')
    idcompetence = data.get('IdCompetence')
    Note = data.get('Note')

    db = get_db()
    c = db.cursor()

    
    if idcompetence:
        c.execute("INSERT INTO CompetencesIntervenant (IdIntervenant, IdCompetence, Note) VALUES (?, ?, ?)", (int(IdIntervenant), int(idcompetence), Note))
        db.commit()
        c.close()
        return ({'message': 'Compétence ajoutée'}, 200)
    else:
        return ({'erreur': 'Compétence non trouvée'}, 404)


@api.route('/ajout_nouvelle_competence', methods=['POST']) #ajout d'une nouvelle competence dans bdd
def ajout_nouvelle_competence():
    data = request.get_json()
    Nomcompetence = data.get('Nomcompetence')

    db = get_db()
    c = db.cursor()
    try:
        c.execute("INSERT INTO Competences (Nom) VALUES (?)", (Nomcompetence,))
        db.commit()
        c.close()
        return ({'message': 'Nouvelle compétence ajoutée'}, 200)
    except Exception as e:
        db.rollback()
        return ({'erreur bdd': str(e)}, 400)


@api.route('/delete_competence_intervenant', methods=['DELETE']) #suppression d'une competence a un intervenant
def supp_competence():
    try:
        data = request.get_json()
        IdIntervenant = data.get('IdIntervenant')
        IdCompetence = data.get('IdCompetence')

        db = get_db()
        c = db.cursor()

        c.execute("DELETE FROM CompetencesIntervenant WHERE IdIntervenant = ? AND IdCompetence = ?", (int(IdIntervenant), int(IdCompetence)))
        db.commit()
        c.close()
        return {'message': 'Compétence supprimée'}, 200

    except Exception as e:
        db.rollback()
        return {'erreur de base de donnees': str(e)}, 400


@api.route('/competence_edit', methods=['PUT'])
def modifcompetence():

    data = request.get_json()

    if not data:
        return ({'erreur': 'JSON requis'}, 400)
    
    IdIntervenant = data.get('IdIntervenant')
    idCompetence = data.get('IdCompetence')
    Note = data.get('Note')

    try:
        db = get_db()
        c = db.cursor()

        c.execute(
            """
            UPDATE CompetencesIntervenant 
            SET Note = ?
            WHERE IdIntervenant = ? AND IdCompetence = ?
            """,
            (Note, int(IdIntervenant), int(idCompetence)),)

        db.commit()
        c.close()
        return ({'message': 'compétence modifiée'}, 200)

    except Exception as e:
        db.rollback()
        return ({'erreur bdd': str(e)}, 400)


"""Disponibilités intervenants"""

@api.route('/edit_disponibilites/<int:IdDispo>', methods=['PUT'])
def edit_dispo(IdDispo):

    data = request.get_json()

    if not data:
        return ({'erreur': 'JSON requis'}, 400)
    
    debut = data.get('debut')
    fin = data.get('fin')

    try:
        db = get_db()
        c = db.cursor()

        c.execute(
            """
            UPDATE DisponibiliteIntervenant 
            SET DateDebut = ?, DateFin = ?
            WHERE IdDisponibilite = ?
            """,
            (debut, fin, int(IdDispo)),)
        db.commit()
        return ({'message': 'créneau modifié'}, 200)

    except Exception as e:
        db.rollback()
        return ({'erreur bdd': str(e)}, 400)

    
@api.route('/get_disponibilites/<int:IdIntervenant>', methods=['GET'])
def get_dispo(IdIntervenant):
    db = get_db()
    c = db.cursor()
    c.execute("""
        SELECT DateDebut, DateFin, IdDisponibilite
        FROM DisponibiliteIntervenant
        WHERE IdIntervenant = ?
        ORDER BY DateDebut""", (IdIntervenant,))
    disponibilites = c.fetchall()
    return jsonify(disponibilites), 200


@api.route('/add_disponibilites', methods=['POST'])
def add_dispo():

    data = request.get_json()
    debut = data.get('debut')
    fin = data.get('fin')
    intervenant_id = data.get('intervenant_id')
    
    if not data:
        return jsonify({'erreur': 'JSON requis'}), 400
    
    db = get_db()
    c = db.cursor()
    
    c.execute("""
        INSERT INTO DisponibiliteIntervenant (DateDebut, DateFin, IdIntervenant)
        VALUES (?, ?, ?)
    """, (debut, fin, intervenant_id))
    db.commit()
    
    return jsonify({'message': 'créneau modifié'}), 201
    

@api.route('/supp_disponibilites/<int:IdDispo>', methods=['DELETE'])
def supp_dispo(IdDispo):
    db = get_db()
    c = db.cursor()
    c.execute("DELETE FROM DisponibiliteIntervenant WHERE IdDisponibilite = ?", (IdDispo,))
    db.commit()
    
    if c.rowcount == 0:
        return jsonify({'error': 'Disponibilité non trouvée'}), 404
    
    return jsonify({'message': 'Disponibilité supprimée'}), 200



"""profil utilisateur"""

@api.route('/profil_user/modifier/<int:IdUtilisateur>', methods=['PUT'])
def ModifProfilUser(IdUtilisateur):

    data = request.get_json()

    if not data:
        return ({'erreur': 'JSON requis'}, 400)
    
    nom = data.get('nom')
    prenom = data.get('prenom')
    email = data.get('email')


    try:
        db = get_db()
        c = db.cursor()

        c.execute(
            """
            UPDATE Utilisateur  
            SET NomUtilisateur = ?, PrenomUtilisateur = ?, EmailUtilisateur = ?
            WHERE IdUtilisateur = ?
            """,
            (nom, prenom, email, int(IdUtilisateur)),)

        db.commit()
        c.close()
        return ({'message': 'Profil modifié'}, 200)

    except Exception as e:
        db.rollback()
        return ({'erreur bdd': str(e)}, 400)


    
@api.route('/api/upload', methods=['POST'])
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
    headers = ["nomclient", "prenomclient", "emailclient", "secteurclient"]
    delimiter = ";"
    db = get_db()
    c = db.cursor()
    try:
        wrapper = TextIOWrapper(file, encoding="utf-8", newline="")
        reader = csv.DictReader(wrapper, delimiter=delimiter)
        reader.fieldnames = [h.strip().lstrip("\ufeff").lower() for h in reader.fieldnames] 
        if reader.fieldnames != headers:
            raise ValueError(f"Entêtes invalides : {reader.fieldnames}")
        c.execute("SELECT NomClient FROM Client")
        existing_name = {row[0].lower() for row in c.fetchall() if row[0]}
        for line_num, row in enumerate(reader, start=2):
            nom = row["nomclient"].strip().lower()
            email = row["emailclient"].strip().lower()
            secteur = row["secteurclient"].strip().lower()
            if nom in existing_name:
                continue
            c.execute("INSERT INTO Client (NomClient, EmailClient, SecteurClient) VALUES (?, ?, ?)",(nom, email, secteur))
            existing_name.add(nom)
        db.commit()
        c.close()
        return jsonify({"success": True, "message": "Import réussi"}), 201
    except Exception as e:
        db.rollback()
        return jsonify({"error":True,"message": str(e)}), 400
    
def ApiExport():
    db = get_db()
    c = db.cursor()
    c.execute("SELECT NomClient, PrenomClient, EmailClient, SecteurClient FROM Client")
    rows = c.fetchall()
    with open('client.csv','w',newline='', encoding="utf-8-sig") as f:
        writer=csv.writer(f, delimiter=';')
        writer.writerow([i[0] for i in c.description])
        writer.writerows(rows)
    c.close()
    return jsonify({'success':True}),201

@api.route('/api/uploadmission', methods=['POST'])
def ApiUploadMission(file):
    try:
        file.stream.seek(0)
        wrapper = TextIOWrapper(file.stream, encoding="utf-8", newline="")
        csv.Sniffer().sniff(wrapper.read(2048))
        # IMPORTANT
        file.stream.seek(0)
        message = ApiInsertCSVMission(file.stream)
        return message
    except Exception as e:
        return jsonify({"error": True, "message": str(e)}), 400
        
def ApiInsertCSVMission(file):
    headers = ["titremission", "descriptionmission", "chargehoraire", "deadline", "datedecreation", "nomclient", "drivemission"]
    delimiter = ";"
    db = get_db()
    c = db.cursor()
    try:
        wrapper = TextIOWrapper(file, encoding="utf-8", newline="")
        reader = csv.DictReader(wrapper, delimiter=delimiter)
        reader.fieldnames = [h.strip().lstrip("\ufeff").lower() for h in reader.fieldnames] 
        if set(reader.fieldnames) != set(headers):
            raise ValueError(f"Entêtes invalides : {reader.fieldnames}")
        c.execute("SELECT TitreMission FROM Mission")
        existing_name = {row[0].lower() for row in c.fetchall() if row[0]}
        for line_num, row in enumerate(reader, start=2):
            nom = row["titremission"].strip().lower()
            desc = row["descriptionmission"].strip().lower()
            charge = row["chargehoraire"].strip().lower()
            deadline = row["deadline"].strip().lower()
            creation = row["datedecreation"].strip().lower()
            client = row["nomclient"].strip().lower()
            lien = row["drivemission"].strip().lower()
            if nom in existing_name:
                continue
            c.execute("SELECT IdClient FROM Client WHERE NomClient =?",(client,))
            result=c.fetchone()
            if not result:
                continue
            idclient = result[0]
            c.execute('''INSERT INTO Mission (TitreMission, DescriptionMission, ChargeHoraire, Deadline, DateDeCreation, IdClient, DriveMission) 
                      VALUES (?, ?, ?,?,?,?,?)''',(nom, desc, charge, deadline,creation,idclient,lien))
            existing_name.add(nom)
        db.commit()
        c.close()
        return jsonify({"success": True, "message": "Import réussi"}), 201
    except Exception as e:
        db.rollback()
        return jsonify({"error":True,"message": str(e)}), 400
    
def ApiExportMission():
    db = get_db()
    c = db.cursor()
    c.execute('''SELECT M.TitreMission, M.DescriptionMission, M.ChargeHoraire, M.Deadline, DATE(M.DateDeCreation) || CHAR(10) || TIME(M.DateDeCreation) AS DateDeCreation, C.NomClient, M.DriveMission 
              FROM Mission AS M LEFT JOIN Client AS C ON M.IdClient=C.IdClient''')
    rows = c.fetchall()
    with open('mission.csv','w',newline='', encoding="utf-8-sig") as f:
        writer=csv.writer(f, delimiter=';')
        writer.writerow([i[0] for i in c.description])
        writer.writerows(rows)
    c.close()
    return jsonify({'success':True}),201