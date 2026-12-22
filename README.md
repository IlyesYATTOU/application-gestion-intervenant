# SCEP — Gestion de projets et matching d'intervenants

Application web Flask qui aide l'association TNS à suivre ses clients, ses missions, ses projets et ses intervenants, et à trouver les intervenants adaptés à une mission.

Projet PPII réalisé à TELECOM Nancy (semestre 5, 2025-2026).

## Fonctionnalités

- **Clients** : ajout, modification, import et historique des interactions
- **Missions** : création avec compétences requises, échéance et charge horaire, import et export
- **Projets** : suivi de l'avancement et tableau Kanban par jalons
- **Intervenants** : compétences notées, disponibilités et profil
- **Matching** : recherche des intervenants adaptés à une mission selon leurs compétences et leurs disponibilités
- **Comptes** : inscription, connexion et modification du mot de passe

## Installation

Prérequis : Python 3.10 ou plus récent.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirement.txt
```

### Configuration

```bash
cp .env.example .env
```

| Variable | Rôle |
|---|---|
| `SECRET_TOKEN` | Clé de signature des sessions. Si elle est vide, une clé temporaire est générée à chaque démarrage. |
| `IA_API_KEY` | Facultatif. Clé du service d'IA qui rapproche les compétences. Sans elle, la route `/api/ia` répond 503 et le reste fonctionne. |

Ne commitez jamais le fichier `.env`.

### Base de données

La base n'est pas versionnée. Créez une base SQLite vide à partir du schéma :

```bash
mkdir -p instance
python3 -c "import sqlite3; sqlite3.connect('instance/BDD_PP2I.db').executescript(open('BaseDeDonnees/BddSchema.txt').read())"
```

## Lancement

```bash
flask --app app run
```

Ouvrez ensuite http://127.0.0.1:5000 et créez un compte.

## Tests

```bash
pip install pytest
python -m pytest blueprints/api/test_init.py
```

## Structure

```text
app.py               Point d'entrée et configuration
blueprints/          Un module par domaine (client, mission, projet, matching, api…)
static/              Styles, images et scripts
BaseDeDonnees/       Schéma SQL et sa documentation
gestion_de_projet/   Comptes rendus de réunion et diagramme de Gantt
Documentations.md    Guide d'utilisation
```

## Équipe

Ilyes Yattou, Wissem Zidane, Mélanie Wang et Quentin Bravo.
