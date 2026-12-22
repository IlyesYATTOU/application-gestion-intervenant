"""Tests de l'application complète sur une base SQLite temporaire, sans appel réseau."""
import io
import sqlite3
from pathlib import Path
from unittest.mock import patch

import pytest

from app import app as application

SCHEMA = Path(__file__).parent.parent / 'BaseDeDonnees' / 'BddSchema.sql'


@pytest.fixture
def client(tmp_path, monkeypatch):
    base = sqlite3.connect(tmp_path / 'BDD_PP2I.db')
    base.executescript(SCHEMA.read_text(encoding='utf-8'))
    base.close()
    monkeypatch.setattr(application, 'instance_path', str(tmp_path))
    monkeypatch.delenv('IA_API_KEY', raising=False)
    client = application.test_client()
    client.post('/register', data={'nom': 'Test', 'prenom': 'Alice', 'mail': 'alice@example.test', 'psw': 'essai'})
    reponse = client.post('/login', data={'mail': 'alice@example.test', 'psw': 'essai'})
    assert reponse.headers['Location'] == '/accueil'
    return client


def test_page_protegee_sans_connexion(client):
    client.get('/logout')
    assert '/login' in client.get('/GestionClients').headers['Location']


def test_import_clients_avec_doublon_puis_export(client):
    contenu = 'NomClient;EmailClient;SecteurClient\nBeta;b@b.test;Santé\nBeta;b@b.test;Santé\n'
    fichier = (io.BytesIO(contenu.encode()), 'clients.csv')
    client.post('/file_upload', data={'file': fichier})

    export = client.get('/file_import')
    assert export.mimetype == 'text/csv'
    assert export.text.splitlines() == ['NomClient;EmailClient;SecteurClient', 'Beta;b@b.test;Santé']


def test_historique_client_inconnu(client):
    assert client.get('/historique/999').status_code == 404


def test_intervenant_email_deja_utilise(client):
    donnees = {'nom': 'Durand', 'prenom': 'Paul', 'email': 'p@d.test', 'disponibilite': '10'}
    client.post('/submit_intervenant', data=donnees)
    reponse = client.post('/submit_intervenant', data=donnees, follow_redirects=True)
    assert 'cet email est déjà utilisé' in reponse.text
    assert len(client.get('/api/Intervenants/get').json) == 1


def test_ia_sans_cle(client):
    with patch('requests.post') as appel:
        assert client.post('/api/ia/SynonymeCompetences/1').status_code == 503
    appel.assert_not_called()


def test_profil_intervenant_sans_identifiant(client):
    assert client.get('/profil_intervenant').headers['Location'] == '/intervenants'
    assert client.get('/profil_intervenant?id=abc').headers['Location'] == '/intervenants'
