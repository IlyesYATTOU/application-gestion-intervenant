import pytest
from unittest.mock import patch
from flask import Flask
from blueprints.api import api
from blueprints.api.client import ClientApi
from blueprints.api.mission import MissionApi


@pytest.fixture
def app():
    # On crée une app Flask pour les tests
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.register_blueprint(api)
    app.register_blueprint(ClientApi)
    app.register_blueprint(MissionApi)
    return app


@pytest.fixture
def client(app):
    # On crée un client test
    return app.test_client()

""" Pour les projets """

# On teste la route /api/projets avec la méthode POST qui doit permettre de créer un projet
class TestApiCreationProjet:
    @patch('blueprints.api.get_db')
    def test_creation_projet(self, mock_get_db, client):
        # On teste si le projet se crée dans la db
        # On simule la db avec un mock
        mock_cursor = mock_get_db.return_value.cursor.return_value
        
        # On propose un jeu de test valide, un payload JSON
        payload = {
            'nom': 'Test_Nom_Projet',
            'nomCommanditaire': 'Test_Commanditaire',
            'status': '1',
            'start_date': '2025-12-1'
        }
        
        # On envoie la requête POST
        response = client.post('/api/projets',
                              json=payload,
                              content_type='application/json')
        
        # On vérifie qu'elle passe bien
        assert response.status_code == 201 # message de réussite
        assert response.json == {'message': 'Projet ajouté'}
        
        # On vérifie que les bonnes méthodes ont été appelées, et qu'il n'y a pas eu d'erreur
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.commit.assert_called_once()

    @patch('blueprints.api.get_db')
    def test_creation_projet_exception(self, mock_get_db, client):
        # On simule ici une exception lors de l'insertion en base de données
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")
        
        payload = {
            'nom': 'Test_Nom_Projet',
            'nomCommanditaire': 'Test_Commanditaire',
            'status': '1',
            'start_date': '2025-12-1'
        }
        
        # On envoie la requête POST
        response = client.post('/api/projets',
                              json=payload,
                              content_type='application/json')
        
        # On vérifie qu'elle renvoie une erreur 400
        assert response.status_code == 400
        assert 'erreur de base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur de base de donnees'] # message d'erreur choisi si Exception
        
        # On vérifie que rollback a été appelé
        mock_get_db.return_value.rollback.assert_called_once()

    @patch('blueprints.api.get_db')
    def test_creation_projet_champ_manquant(self, mock_get_db, client):
        # On simule ici un payload avec des champs manquants
        mock_cursor = mock_get_db.return_value.cursor.return_value
        
        payload = {
            'nom': 'Test_Nom_Projet',
            'status': '1'
            # Les champs manquants sont nomCommanditaire et start_date
        }
        
        # On envoie la requête POST
        response = client.post('/api/projets',
                              json=payload,
                              content_type='application/json')
        
        # On vérifie qu'elle passe bien avec des valeurs None pour les champs manquants
        assert response.status_code == 201
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.commit.assert_called_once()

    @patch('blueprints.api.get_db')
    def test_creation_projet_invalid_statut(self, mock_get_db, client):
        # On simule ici un payload avec un statut invalide (pas un int)
        app = client.application
        app.config['PROPAGATE_EXCEPTIONS'] = True
        
        payload = {
            'nom': 'Projet Test',
            'nomCommanditaire': 'Commanditaire Test',
            'status': 'pas un int',  # Invalide
            'start_date': '2025-12-27'
        }
        
        # On envoie la requête POST et on s'attend à une ValueError
        with pytest.raises(ValueError):
            response = client.post('/api/projets',
                                  json=payload,
                                  content_type='application/json')

    @patch('blueprints.api.get_db')
    def test_creation_projet_no_json(self, mock_get_db, client):
        # On simule une requête sans payload JSON

        response = client.post('/api/projets')
        
        # On vérifie qu'elle renvoie une erreur 415, c'est-à-dire qu'il manque le JSON 
        # (le serveur refuse la requête, car le format de la charge utile (payload) n'est pas pris en charge)
        assert response.status_code == 415

# On teste la route /api/clients avec la méthode GET qui doit permettre de récupérer les clients avec leurs projets et avancements
class TestApiRecuperationClientProjetAvancement:
    @patch('blueprints.api.get_db')
    def test_recuperation_clients_projets_avancement(self, mock_get_db, client):
        # On simule la base de données avec un payload fictif
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.fetchall.return_value = [
            ('Client A', 'Projet X', 50.0),
            ('Client B', 'Pas de projet', 0),
            ('Client C', 'Projet Y', 100.0)
        ]
        
        # On envoie la requête GET
        response = client.get('/api/clients')
        
        # On vérifie qu'elle passe bien
        assert response.status_code == 200
        
        # On vérifie que les données retournées sont correctes
        expected_data = [
            ['Client A', 'Projet X', 50.0],
            ['Client B', 'Pas de projet', 0],
            ['Client C', 'Projet Y', 100.0]
        ]
        assert response.json == expected_data
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.commit.assert_called_once()

# On teste la route /api/projets avec la méthode GET qui doit permettre d'afficher les projets
class TestApiAfficherProjets:
    @patch('blueprints.api.get_db')
    def test_afficher_projets(self, mock_get_db, client):
        # On simule la base de données avec un payload fictif
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.fetchall.return_value = [
            (1, 'Projet A', 1, 1, 'Client A', '2025-12-1'),
            (2, 'Projet B', 2, 2, 'Client B', '2026-01-1')
        ]
        
        # On envoie la requête GET
        response = client.get('/api/projets')
        
        # On vérifie qu'elle passe bien
        assert response.status_code == 200
        
        # On vérifie que les données retournées sont correctes
        expected_data = [
            {'IdProjet': 1, 'NomProjet': 'Projet A', 'Status': 1, 'IdClient': 1, 'NomClient': 'Client A', 'DateDeCreation': '2025-12-1'},
            {'IdProjet': 2, 'NomProjet': 'Projet B', 'Status': 2, 'IdClient': 2, 'NomClient': 'Client B', 'DateDeCreation': '2026-01-1'}
        ]
        assert response.json == expected_data
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.close.assert_called_once()

# On teste la route /api/kanban/<id_projet> avec la méthode GET qui doit permettre d'afficher le kanban d'un projet
class TestApiKanbanProjet:
    @patch('blueprints.api.get_db')
    def test_kanban_projet(self, mock_get_db, client):
        # On simule la base de données avec un payload fictif
        mock_cursor = mock_get_db.return_value.cursor.return_value

        # On simule deux payloads : un pour le projet, un pour les jalons
        mock_cursor.fetchone.return_value = (1, 'Projet A', 1, 1, 'Client A', '2025-12-1')
        mock_cursor.fetchall.return_value = [
            ('Jalon 1', 0, '2025-12-1', 1),
            ('Jalon 2', 0.5, '2025-12-2', 2),
            ('Jalon 3', 1, '2025-12-3', 3),
        ]
        
        # On envoie la requête GET
        response = client.get('/api/kanban/1')
        
        # On vérifie qu'elle passe bien
        assert response.status_code == 200
        
        # On vérifie que les données retournées sont correctes
        expected_data = {
            'projet': {
                'IdProjet': 1,
                'NomProjet': 'Projet A',
                'Status': 1,
                'IdClient': 1,
                'NomClient': 'Client A',
                'DateDeCreation': '2025-12-1'
            },
            'jalons': {
                'a_faire': [
                    {'NomJalons': 'Jalon 1', 'StatusJalons': 0, 'DatePrevue': '2025-12-1', 'IdJalons': 1},
                ],
                'en_cours': [
                    {'NomJalons': 'Jalon 2', 'StatusJalons': 0.5, 'DatePrevue': '2025-12-2', 'IdJalons': 2},
                ],
                'termine': [
                    {'NomJalons': 'Jalon 3', 'StatusJalons': 1, 'DatePrevue': '2025-12-3', 'IdJalons': 3},
                ]
            }
        }
        assert response.json == expected_data
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        assert mock_cursor.execute.call_count == 2
        mock_get_db.return_value.close.assert_called_once()

# On teste la route /api/jalon/<id_jalon> avec la méthode GET qui doit permettre d'afficher un jalon spécifique
class TestApiGetJalon:
    @patch('blueprints.api.get_db')
    def test_get_jalon(self, mock_get_db, client):
        # On simule la base de données avec un payload fictif

        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.fetchone.return_value = (1, 'Jalon 1', 0.5, '2025-12-1', 1)
        
        # On envoie la requête GET
        response = client.get('/api/jalon/1')
        
        # On vérifie qu'elle passe bien
        assert response.status_code == 200
        
        # On vérifie que les données retournées sont correctes
        expected_data = {
            'IdJalons': 1,
            'NomJalons': 'Jalon 1',
            'StatusJalons': 0.5,
            'DatePrevue': '2025-12-1',
            'IdProjet': 1
        }
        assert response.json == expected_data
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.close.assert_called_once()

    @patch('blueprints.api.get_db')
    def test_get_jalon_not_found(self, mock_get_db, client):
        # On simule la base de données où le jalon n'existe pas (erreur 404)

        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.fetchone.return_value = None
        
        # On envoie la requête GET
        response = client.get('/api/jalon/999')  # ID de jalon inexistant
        
        # On vérifie qu'elle renvoie une erreur 404
        assert response.status_code == 404
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.close.assert_called_once()

# On teste la route /api/jalon/edit/<id_jalon> avec la méthode POST qui doit permettre de modifier un jalon
class TestApiModifierJalon:
    @patch('blueprints.api.get_db')
    def test_modifier_jalon(self, mock_get_db, client):
        # On simule la base de données avec un payload fictif

        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.fetchone.return_value = (1, 'Jalon 1', 0.5, '2025-12-1', 1)

        payload = {
            'nom': 'Jalon Modifié',
            'status': '1',
            'date': '2025-12-31',
            'avancement': 100
        }
        
        # On envoie la requête POST pour modifier le jalon
        response = client.post('/api/jalon/edit/1',
                               json=payload,
                               content_type='application/json')
        
        # On vérifie qu'elle passe bien
        assert response.status_code == 200
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_get_db.return_value.commit.assert_called_once()
        mock_get_db.return_value.close.assert_called_once()
    
    @patch('blueprints.api.get_db')
    def test_modifier_jalon_exception(self, mock_get_db, client):
        # On simule ici une exception lors de la modification en base de données
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")
        
        payload = {
            'nom': 'Jalon Modifié',
            'status': '1',
            'date': '2025-12-31',
            'avancement': 100
        }
        
        # On envoie la requête POST pour modifier le jalon
        response = client.post('/api/jalon/edit/1',
                               json=payload,
                               content_type='application/json')
        
        # On vérifie qu'elle renvoie une erreur 400
        assert response.status_code == 400
        assert 'erreur de base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur de base de donnees'] # message d'erreur choisi si Exception
        
        # On vérifie que rollback a été appelé
        mock_get_db.return_value.rollback.assert_called_once()

# On teste la route /api/jalon/delete/<id_jalon> avec la méthode DELETE qui doit permettre de supprimer un jalon
class TestApiSupprimerJalon:
    @patch('blueprints.api.get_db')
    def test_supprimer_jalon(self, mock_get_db, client):
        # On simule la base de données avec un payload fictif

        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.fetchone.return_value = (1,)  # IdProjet associé au jalon
        
        # On envoie la requête DELETE pour supprimer le jalon
        response = client.delete('/api/jalon/delete/1')
        
        # On vérifie qu'elle passe bien
        assert response.status_code == 200
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_get_db.return_value.commit.assert_called_once()
        mock_get_db.return_value.close.assert_called_once()

    @patch('blueprints.api.get_db')
    def test_supprimer_jalon_exception(self, mock_get_db, client):
        # On simule la base de données avec une erreur
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")

        # On envoie la requête DELETE pour supprimer le jalon
        response = client.delete('/api/jalon/delete/1')

        # On vérifie qu'il y a bien une erreur 400
        assert response.status_code == 400

        assert 'erreur de base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur de base de donnees'] # message d'erreur choisi si Exception
        
        # On vérifie que rollback a été appelé
        mock_get_db.return_value.rollback.assert_called_once()

    @patch('blueprints.api.get_db')
    def test_supprimer_jalon_not_found(self, mock_get_db, client):
        # On simule la base de données où le jalon n'existe pas

        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.fetchone.return_value = None  # Le jalon n'existe pas
        
        # On envoie la requête DELETE pour supprimer le jalon
        response = client.delete('/api/jalon/delete/217217')  # ID de jalon inexistant
        
        # On vérifie qu'elle renvoie une erreur 404
        assert response.status_code == 404

        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.close.assert_called_once()

# On teste la route /api/jalon/create/<id_projet> avec la méthode POST qui doit permettre de créer un jalon
class TestApiCreerJalon:
    @patch('blueprints.api.get_db')
    def test_creer_jalon(self, mock_get_db, client):
        # On simule la base de données avec un payload fictif

        mock_cursor = mock_get_db.return_value.cursor.return_value
        
        payload = {
            'nom': 'Nouveau Jalon',
            'date': '2025-12-31',
            'status': 'en_cours',
            'avancement': 50
        }
        
        # On envoie la requête POST pour créer le jalon
        response = client.post('/api/jalon/create/1',
                               json=payload,
                               content_type='application/json')
        
        # On vérifie qu'elle passe bien
        assert response.status_code == 201
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_get_db.return_value.commit.assert_called_once()
        mock_get_db.return_value.close.assert_called_once()

    @patch('blueprints.api.get_db')
    def test_creer_jalon_exception(self, mock_get_db, client):
        # On simule ici une exception lors de l'insertion en base de données
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")
        
        payload = {
            'nom': 'Nouveau Jalon',
            'date': '2025-12-31',
            'status': 'en_cours',
            'avancement': 50
        }
        
        # On envoie la requête POST pour créer le jalon
        response = client.post('/api/jalon/create/1',
                               json=payload,
                               content_type='application/json')
        
        # On vérifie qu'elle renvoie une erreur 400
        assert response.status_code == 400
        assert 'erreur de base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur de base de donnees'] # message d'erreur choisi si Exception
        
        # On vérifie que rollback a été appelé
        mock_get_db.return_value.rollback.assert_called_once()
    
    @patch('blueprints.api.get_db')
    def test_creer_jalon_invalid_status(self, mock_get_db, client):
        # On simule ici un payload avec un statut invalide

        payload = {
            'nom': 'Nouveau Jalon',
            'date': '2025-12-31',
            'status': 'pas un int',
            'avancement': 50
        }
        
        # On envoie la requête POST pour créer le jalon
        response = client.post('/api/jalon/create/1',
                               json=payload,
                               content_type='application/json')
        
        # On vérifie que la requête passe quand même
        # Par défaut, on met 0 comme statut
        assert response.status_code == 201
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_get_db.return_value.commit.assert_called_once()
        mock_get_db.return_value.close.assert_called_once()


""" Pour les clients """
class TestApiRecuperationClients:
    @patch('blueprints.api.client.get_db')
    def test_recuperation_clients(self, mock_get_db, client):
        # On simule la base de données avec un payload fictif
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.fetchall.return_value = [
            (1, 'Client A', 'client_a@gmail.com', 'Secteur A', '2025-12-1'),]
        # On envoie la requête GET
        response = client.get('/api/client/get')   
        # On vérifie qu'elle passe bien
        assert response.status_code == 200
        # On vérifie que les données retournées sont correctes
        expected_data = [
            {
                'IdClient': 1,
                'NomClient': 'Client A',
                'EmailClient': 'client_a@gmail.com',
                'SecteurClient': 'Secteur A',
                'DerniereModification': '2025-12-1'
            },
        ]
        assert response.json == expected_data
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
    
    @patch('blueprints.api.client.get_db')
    def test_recuperation_clients_exception(self, mock_get_db, client):
        # On simule ici une exception lors de la récupération en base de données
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")
        
        # On envoie la requête GET
        response = client.get('/api/client/get')   
        # On vérifie qu'elle renvoie une erreur 500
        assert response.status_code == 500
        assert 'erreur base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur base de donnees'] # message d'erreur choisi si Exception
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()

class TestApiCreationClient:
    @patch('blueprints.api.client.get_db')
    def test_creation_client(self, mock_get_db, client):
        # On teste si le client se crée dans la db
        # On simule la db avec un mock
        mock_cursor = mock_get_db.return_value.cursor.return_value
        
        # On propose un jeu de test valide, un payload JSON
        payload = {
            'nom': 'Client Test',
            'email': 'client@test.com',
            'secteur': 'Secteur Test',
        }
        # On envoie la requête POST
        response = client.post('/api/client/create',
                              json=payload,
                              content_type='application/json')
        # On vérifie qu'elle passe bien
        assert response.status_code == 201 # message de réussite
        assert response.json == {'message': 'Client cree avec succes'}  

        # On vérifie que les bonnes méthodes ont été appelées, et qu'il n'y a pas eu d'erreur
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.commit.assert_called_once()

    @patch('blueprints.api.client.get_db')
    def test_creation_client_exception(self, mock_get_db, client):
        # On simule ici une exception lors de l'insertion en base de données
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")
        
        payload = {
            'nom': 'Client Test',
            'email': 'client@test.com',
            'secteur': 'Secteur Test',
        }

        # On envoie la requête POST
        response = client.post('/api/client/create',
                                json=payload,  
                                content_type='application/json')
        # On vérifie qu'elle renvoie une erreur 500
        assert response.status_code == 500
        assert 'erreur base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur base de donnees'] # message d'erreur choisi si Exception
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()

class TestApiSuppressionClient:
    @patch('blueprints.api.client.get_db')
    def test_suppression_client(self, mock_get_db, client):
        # On simule la db avec un mock
        mock_cursor = mock_get_db.return_value.cursor.return_value
        
        # On envoie la requête DELETE pour supprimer le client
        response = client.delete('/api/client/delete/1')
        
        # On vérifie qu'elle passe bien
        assert response.status_code == 200
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.commit.assert_called_once()
        mock_cursor.close.assert_called_once()

    @patch('blueprints.api.client.get_db')
    def test_suppression_client_exception(self, mock_get_db, client):
        # On simule la base de données avec une erreur
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")

        # On envoie la requête DELETE pour supprimer le client
        response = client.delete('/api/client/delete/1')

        # On vérifie qu'il y a bien une erreur 500
        assert response.status_code == 500

        assert 'erreur base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur base de donnees'] # message d'erreur choisi si Exception
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()

    @patch('blueprints.api.client.get_db')
    def test_suppression_client_not_found(self, mock_get_db, client):
        # On simule la base de données où le client n'existe pas

        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.rowcount = 0  # Aucun client supprimé
        
        # On envoie la requête DELETE pour supprimer le client
        response = client.delete('/api/client/delete/217217')  # ID de client inexistant
        
        # La route retourne quand même 200 même si aucun client n'a été supprimé
        assert response.status_code == 200

        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.commit.assert_called_once()
        mock_cursor.close.assert_called_once()

class TestApiModificationClient:
    @patch('blueprints.api.client.get_db')
    def test_modification_client(self, mock_get_db, client):
        # On simule la db avec un mock
        mock_cursor = mock_get_db.return_value.cursor.return_value
        
        # On propose un jeu de test valide, un payload JSON
        payload = {
            'NomClient': 'Client Modif',
            'EmailClient': 'client@modif.com',
            'SecteurClient': 'Secteur Modif',
        }
        # On envoie la requête PUT
        response = client.put('/api/client/modifier/1',
                              json=payload,
                              content_type='application/json')
        # On vérifie qu'elle passe bien
        assert response.status_code == 200 # message de réussite
        assert response.json == {'message': 'Client modifie avec succes'}

        # On vérifie que les bonnes méthodes ont été appelées, et qu'il n'y a pas eu d'erreur
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.commit.assert_called_once()

    @patch('blueprints.api.client.get_db')
    def test_modification_client_exception(self, mock_get_db, client):
        # On simule ici une exception lors de la modification en base de données
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")
        
        payload = {
            'NomClient': 'Client Modif',
            'EmailClient': 'client@modif.com', 
            'SecteurClient': 'Secteur Modif',
        }
        # On envoie la requête PUT
        response = client.put('/api/client/modifier/1',
                              json=payload,
                              content_type='application/json')
        # On vérifie qu'elle renvoie une erreur 500
        assert response.status_code == 500
        assert 'erreur base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur base de donnees'] # message d'erreur choisi si Exception
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()

class TestApiRecuperationDetailClient:
    @patch('blueprints.api.client.get_db')
    def test_recuperation_detail_client(self, mock_get_db, client):
        # On simule la base de données avec un payload fictif
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.fetchone.return_value = (1, 'Client A', 'client@a.com', 'Secteur A')

        # On envoie la requête GET
        response = client.get('/api/client/get/1')

        # On vérifie qu'elle passe bien
        assert response.status_code == 200
        # On vérifie que les données retournées sont correctes
        expected_data = {
            'IdClient': 1,
            'NomClient': 'Client A',
            'EmailClient': 'client@a.com',
            'SecteurClient': 'Secteur A'
        }
        assert response.json == expected_data   

        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called() 
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()

    @patch('blueprints.api.client.get_db')
    def test_recuperation_detail_client_not_found(self, mock_get_db, client):
        # On simule la base de données où le client n'existe pas

        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.fetchone.return_value = None  # Le client n'existe pas
        
        # On envoie la requête GET
        response = client.get('/api/client/get/217217')  # ID de client inexistant
        
        # On vérifie qu'elle renvoie une erreur 404
        assert response.status_code == 404

        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()
    
    @patch('blueprints.api.client.get_db')
    def test_recuperation_detail_client_exception(self, mock_get_db, client):
        # On simule ici une exception lors de la récupération en base de données
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")
        
        # On envoie la requête GET
        response = client.get('/api/client/get/1')

        # On vérifie qu'elle renvoie une erreur 500
        assert response.status_code == 500
        assert 'erreur base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur base de donnees'] # message d'erreur choisi si Exception
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()


""" Pour les missions """

class TestApiRecuperationInfoSurMission:
    @patch('blueprints.api.mission.get_db')
    def test_recuperation_info_mission(self, mock_get_db, client):
        # On simule la base de données avec un payload fictif
        mock_cursor = mock_get_db.return_value.cursor.return_value
        # La vraie API retourne TitreMission, DescriptionMission, Deadline, ChargeHoraire, DriveMission, NomClient, IdClient
        mock_cursor.fetchone.return_value = ('Mission A', 'Blablabla...', '2025-12-31', 100.0, 'http://drive.google.com/...', 'Client A', 1)
        mock_cursor.fetchall.return_value = []  # Pas de compétences requises

        # On envoie la requête GET
        response = client.get('/api/mission/get/1')

        # On vérifie qu'elle passe bien
        assert response.status_code == 200
        # On vérifie que les données retournées sont correctes
        expected_data = {
            'IdMission': 1,
            'TitreMission': 'Mission A',
            'DescriptionMission': 'Blablabla...',
            'Deadline': '2025-12-31',
            'ChargeHoraire': 100.0,
            'DriveMission': 'http://drive.google.com/...',
            'NomClient': 'Client A',
            'IdClient': 1,
            'Competences': []
        }
        assert response.json == expected_data   

        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called() 
        assert mock_cursor.execute.call_count == 2  # Une pour la mission, une pour les compétences
        mock_cursor.close.assert_called_once()

class TestApiRecuperationListeMission:
    @patch('blueprints.api.mission.get_db')
    def test_recuperation_liste_mission(self, mock_get_db, client):
        # On simule la base de données avec un payload fictif
        mock_cursor = mock_get_db.return_value.cursor.return_value
        
        # Premier fetchall pour les missions
        # Deuxième et troisième fetchall pour les compétences (vides pour ce test)
        mock_cursor.fetchall.side_effect = [
            [
                (1, 'Mission A', 'aaa', 100.0, '2025-12-31', 'http://drive.google.com/a', 'Client A'),
                (2, 'Mission B', 'bbb', 150.0, '2026-01-15', 'http://drive.google.com/b', 'Client B'),
            ],
            [('JavaScript', 8)],  # Compétences pour Mission 1
            [('Python', 5)],      # Compétences pour Mission 2
        ]

        # On envoie la requête GET
        response = client.get('/api/mission/get')

        # On vérifie qu'elle passe bien
        assert response.status_code == 200
        # On vérifie que les données retournées sont correctes
        expected_data = [
            {
                'IdMission': 1,
                'TitreMission': 'Mission A',
                'DescriptionMission': 'aaa',
                'ChargeHoraire': 100.0,
                'Deadline': '2025-12-31',
                'DriveMission': 'http://drive.google.com/a',
                'NomClient': 'Client A', 
                'Competences': [{'nom': 'JavaScript', 'note': 8}]
            },
            {
                'IdMission': 2,
                'TitreMission': 'Mission B',
                'DescriptionMission': 'bbb',
                'ChargeHoraire': 150.0,
                'Deadline': '2026-01-15',
                'DriveMission': 'http://drive.google.com/b',
                'NomClient': 'Client B',
                'Competences': [{'nom': 'Python', 'note': 5}]
            }
        ]
        assert response.json == expected_data   

        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called() 
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()

    @patch('blueprints.api.mission.get_db')
    def test_recuperation_liste_mission_exception(self, mock_get_db, client):
        # On simule ici une exception lors de la récupération en base de données
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")
        
        # On envoie la requête GET
        response = client.get('/api/mission/get')

        # On vérifie qu'elle renvoie une erreur 500
        assert response.status_code == 500
        assert 'erreur base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur base de donnees'] # message d'erreur choisi si Exception
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()

class TestApiCreationMission:
    @patch('blueprints.api.mission.get_db')
    def test_creation_mission(self, mock_get_db, client):
        # On teste si la mission se crée dans la db
        # On simule la db avec un mock
        mock_cursor = mock_get_db.return_value.cursor.return_value
        
        # On propose un jeu de test valide, un payload JSON
        payload = {
            'titre': 'Mission Test',
            'description': 'Description de la mission test',
            'deadline': '2026-03-01',
            'charge_horaire': 35,
            'drive': 'http://drive.google.com/mission_test',
            'id_client': 7,
            'competences': [
                {'nom': 'JavaScript', 'note': 8}
            ]
        }
        # On envoie la requête POST
        response = client.post('/api/mission/create',
                              json=payload,
                              content_type='application/json')
        # On vérifie qu'elle passe bien
        assert response.status_code == 201 # message de réussite
        assert response.json == {'message': 'Mission créée avec succès'}  

        # On vérifie que les bonnes méthodes ont été appelées, et qu'il n'y a pas eu d'erreur
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.commit.assert_called_once()

    @patch('blueprints.api.mission.get_db')
    def test_creation_mission_exception(self, mock_get_db, client):
        # On simule ici une exception lors de l'insertion en base de données
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")
        
        payload = {
            'titre': 'Mission Test',
            'description': 'Description de la mission test',
            'deadline': '2026-03-01',
            'charge_horaire': 35,
            'drive': 'http://drive.google.com/mission_test',
            'id_client': 7,
            'competences': [
                {'nom': 'JavaScript', 'note': 8}
            ]
        }

        # On envoie la requête POST
        response = client.post('/api/mission/create',
                              json=payload,
                              content_type='application/json')
        # On vérifie qu'elle renvoie une erreur 500
        assert response.status_code == 500
        assert 'erreur base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur base de donnees'] # message d'erreur choisi si Exception
        # On vérifie que rollback a été appelé ou que les méthodes appropriées ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()

    @patch('blueprints.api.mission.get_db')
    def test_creation_mission_no_json(self, mock_get_db, client):
        # On simule une requête sans payload JSON

        response = client.post('/api/mission/create')
        
        # On vérifie qu'elle renvoie une erreur 415 (Unsupported Media Type)
        assert response.status_code == 415

class TestApiSuppressionMission:
    @patch('blueprints.api.mission.get_db')
    def test_suppression_mission(self, mock_get_db, client):
        # On simule la db avec un mock
        mock_cursor = mock_get_db.return_value.cursor.return_value
        
        # On envoie la requête DELETE pour supprimer la mission
        response = client.delete('/api/mission/delete/1')
        
        # On vérifie qu'elle passe bien
        assert response.status_code == 200
        assert response.json == {'message': 'Mission supprimée avec succès'}
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.commit.assert_called_once()
        mock_cursor.close.assert_called_once()

    @patch('blueprints.api.mission.get_db')
    def test_suppression_mission_exception(self, mock_get_db, client):
        # On simule la base de données avec une erreur
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")

        # On envoie la requête DELETE pour supprimer la mission
        response = client.delete('/api/mission/delete/1')

        # On vérifie qu'il y a bien une erreur 500
        assert response.status_code == 500

        assert 'erreur base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur base de donnees'] # message d'erreur choisi si Exception
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()

class TestApiModificationMission:
    @patch('blueprints.api.mission.get_db')
    def test_modification_mission(self, mock_get_db, client):
        # On simule la db avec un mock
        mock_cursor = mock_get_db.return_value.cursor.return_value
        
        # On propose un jeu de test valide, un payload JSON
        payload = {
            'TitreMission': 'Mission Modifiée',
            'DescriptionMission': 'Description modifiée',
            'ChargeHoraire': 50,
            'Deadline': '2026-06-01',
            'IdClient': 5,
            'DriveMission': 'http://drive.google.com/modified',
            'Competences': [
                {'Nom': 'Python', 'Note': 9}
            ]
        }
        # On envoie la requête PUT
        response = client.put('/api/mission/modifier/1',
                              json=payload,
                              content_type='application/json')
        # On vérifie qu'elle passe bien
        assert response.status_code == 200 # message de réussite
        assert response.json == {'message': 'Mission modifiée avec succès'}

        # On vérifie que les bonnes méthodes ont été appelées, et qu'il n'y a pas eu d'erreur
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_get_db.return_value.commit.assert_called_once()

    @patch('blueprints.api.mission.get_db')
    def test_modification_mission_exception(self, mock_get_db, client):
        # On simule ici une exception lors de la modification en base de données
        mock_cursor = mock_get_db.return_value.cursor.return_value
        mock_cursor.execute.side_effect = Exception("Erreur SQL")
        
        payload = {
            'TitreMission': 'Mission Modifiée',
            'DescriptionMission': 'Description modifiée',
            'ChargeHoraire': 50,
            'Deadline': '2026-06-01',
            'IdClient': 5,
            'DriveMission': 'http://drive.google.com/modified',
            'Competences': [
                {'Nom': 'Python', 'Note': 9}
            ]
        }
        # On envoie la requête PUT
        response = client.put('/api/mission/modifier/1',
                              json=payload,
                              content_type='application/json')
        # On vérifie qu'elle renvoie une erreur 500
        assert response.status_code == 500
        assert 'erreur base de donnees' in response.json
        assert 'Erreur SQL' in response.json['erreur base de donnees'] # message d'erreur choisi si Exception
        
        # On vérifie que les bonnes méthodes ont été appelées
        mock_get_db.return_value.cursor.assert_called()
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()

    @patch('blueprints.api.mission.get_db')
    def test_modification_mission_no_json(self, mock_get_db, client):
        # On simule une requête sans payload JSON

        response = client.put('/api/mission/modifier/1')
        
        # On vérifie qu'elle renvoie une erreur 415 (Unsupported Media Type)
        assert response.status_code == 415

        