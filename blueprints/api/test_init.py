import pytest
from unittest.mock import patch
from flask import Flask
from blueprints.api import api


@pytest.fixture
def app():
    # On crée une app Flask pour les tests
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.register_blueprint(api)
    return app


@pytest.fixture
def client(app):
    # On crée un client test
    return app.test_client()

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
class TestApiKanbanClient:
    @patch('blueprints.api.get_db')
    def test_kanban_client(self, mock_get_db, client):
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
