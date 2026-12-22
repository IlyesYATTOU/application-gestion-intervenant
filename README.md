# Application de gestion d'intervenants

Application web Flask qui aide l'association TNS à suivre ses clients, ses missions, ses projets et ses intervenants, et à trouver les intervenants adaptés à une mission.

Projet PPII réalisé à TELECOM Nancy (semestre 5, 2025-2026).

**Technologies** : Python, Flask, SQLite, JavaScript, Tailwind CSS

## Aperçu

![Page d'accueil avec les outils et les projets en cours](captures/accueil.png)

**Matching** : l'équipe proposée pour une mission, avec les compétences couvertes.

![Équipe de deux intervenants proposée pour la mission « Site vitrine »](captures/matching.png)

**Kanban** : les jalons d'un projet.

![Tableau Kanban d'un projet avec ses jalons à faire, en cours et terminés](captures/kanban.png)

**Intervenants** : disponibilités et compétences notées.

![Liste des intervenants](captures/intervenants.png)

Les clients, intervenants et projets de ces captures sont fictifs.

## Fonctionnalités

- **Clients** : ajout, modification, import et historique des interactions
- **Missions** : création avec compétences requises, échéance et charge horaire, import et export
- **Projets** : suivi de l'avancement et tableau Kanban par jalons
- **Intervenants** : compétences notées, disponibilités et profil
- **Matching** : recherche des intervenants adaptés à une mission selon leurs compétences et leur temps disponible
- **Comptes** : inscription, connexion et modification du mot de passe

## Installation

Prérequis : Python 3.10 ou plus récent.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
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
python3 -c "import sqlite3; sqlite3.connect('instance/BDD_PP2I.db').executescript(open('BaseDeDonnees/BddSchema.sql').read())"
```

## Lancement

```bash
flask --app app run
```

Ouvrez ensuite http://127.0.0.1:5000 et créez un compte. L'interface charge Tailwind CSS depuis un CDN : sans accès à Internet, les pages s'affichent sans mise en forme.

L'application s'appelle elle-même en HTTP pour utiliser son API. Le serveur doit donc traiter plusieurs requêtes à la fois, ce que `flask run` fait par défaut. N'utilisez pas l'option `--without-threads`.

## Utilisation

La base est vide au départ. Pour obtenir un premier matching :

1. **Clients** : ajoutez un client, par exemple « Acme SA ».
2. **Missions** : ajoutez une mission pour ce client, avec une échéance à venir, une charge de 60 heures et les compétences Python (7/10) et SQL (5/10). Les compétences inconnues sont créées à ce moment-là.
3. **Intervenants** : ajoutez une personne notée 8/10 en Python et une autre notée 9/10 en SQL, disponibles 10 heures par semaine.
4. **Matching** : choisissez la mission. L'application propose l'équipe formée des deux intervenants, avec son score.

Les clients peuvent aussi être importés depuis un fichier CSV en UTF-8, séparé par des points-virgules :

```text
NomClient;EmailClient;SecteurClient
Acme SA;contact@acme.example;Industrie
```

Pour les missions, les colonnes sont `TitreMission;DescriptionMission;ChargeHoraire;Deadline;NomClient;DriveMission`, avec une échéance au format `JJ/MM/AAAA`. L'export des missions contient seulement celles dont l'échéance est passée.

Le guide complet est dans [Documentations.md](Documentations.md).

## Tests

```bash
pip install pytest
python -m pytest
```

Les tests n'utilisent ni la base locale, ni le service d'IA.

## Structure

```text
app.py               Point d'entrée et configuration
blueprints/          Un module par domaine (client, mission, projet, matching, api…)
static/              Styles et images
tests/               Tests de l'API et de l'application
BaseDeDonnees/       Schéma SQL et sa documentation
gestion_de_projet/   Comptes rendus de réunion et diagramme de Gantt
Documentations.md    Guide d'utilisation
captures/            Images de ce README
```

## Limites

- L'application est prévue pour un usage local. Les routes `/api` ne demandent pas de connexion et une partie des formulaires n'a pas de protection CSRF : ne l'exposez pas sur Internet en l'état.
- Tous les comptes ont les mêmes droits. Les champs `Role` et `Permission` de la base ne sont pas utilisés.
- Le matching essaie tous les groupes de une à cinq personnes : le temps de calcul augmente vite avec le nombre d'intervenants.
- Le matching compare le temps hebdomadaire des intervenants à la charge de la mission, sans tenir compte de leurs créneaux de disponibilité.

## Équipe

Ilyes Yattou, Wissem Zidane, Mélanie Wang et Quentin Bravo.
