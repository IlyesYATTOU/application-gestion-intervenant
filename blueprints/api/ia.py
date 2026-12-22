import os
import requests
import json
from flask import Blueprint, request, jsonify, url_for

ia = Blueprint("ia", __name__,url_prefix="/api/ia")


@ia.route('/SynonymeCompetences/<int:IdMission>', methods=['POST', 'GET']) #on se propose d'utiliser l'ia pour le matching
def ia_chat(IdMission):
    cle_api = os.getenv("IA_API_KEY")
    if not cle_api:
        return jsonify({"erreur": "Service d'IA non configuré (IA_API_KEY absente)"}), 503

    mission = requests.get(
        url_for("MissionApi.ApiRecuperationInfoSurMission",
                IdMission=IdMission,
                _external=True)
    ).json()

    intervenants = requests.get(url_for("api.ApiRecuperationIntervenants",_external=True)).json()

    # Extraction
    CompetencesRequises = [
        c['nom'].lower() for c in mission['Competences']
    ]

    CompetencesIntervenants = list({
        ligne[5].strip().lower()
        for ligne in intervenants
        if ligne[5]
    })

    DescriptionMission = mission['DescriptionMission']
    if not mission or 'Competences' not in mission:
        return jsonify({"erreur": "Mission invalide"}), 400
    

    prompt = f"""Tu es un expert IT.

Objectif
- Pour chaque compétence requise de la mission (liste: {CompetencesRequises}), propose des compétences *déjà présentes chez les intervenants* (liste: {CompetencesIntervenants}) qui peuvent servir d'équivalence/synonyme.
- Retourne un score de similarité entre 0 et 1 pour chaque proposition.

Contraintes STRICTES (à respecter absolument)
- Répondre uniquement en JSON valide (pas de texte autour, pas de Markdown).
- Les clés du JSON doivent être EXACTEMENT les chaînes de {CompetencesRequises} (mêmes mots/tirets/accents). Ne renomme pas, ne normalise pas, ne regroupe pas.
- Pour chaque clé, la valeur est une liste de paires ["competence_intervenant", score].
- "competence_intervenant" doit être EXACTEMENT une entrée de {CompetencesIntervenants}. N'invente rien (ex: pas de "rapidite de correction" si ce n'est pas dans la liste).
- Si aucune correspondance pertinente: mets une liste vide [].

Règles de scoring (guide)
- 1.00 : identique (après casse/espaces).
- 1.00: variante très proche (ex: Flask => Framework Flask, Physique chimie => Physique car Physique est inclue dans physique chimie, Python => Langage python, Sql implique les differents type d'sql avec en fonction du type un ecart plus ou moins grand; ; tirets/espaces/mots ajoutés).
- 0.80 0.99 : relation forte mais pas quasi-identique (ex: framework vs langage, lib vs techno).
- <0.80 : dependant du contexte, peut être pertinent ou pas. Utilise ton jugement d'expert IT.

Contexte mission 
{DescriptionMission}

Format attendu (exemple de structure)
{{
  "<competence_requise_exacte>": [["<competence_intervenant_exacte>", 0.98]],
  "<autre_competence_requise_exacte>": []
}}
"""
    
    response = requests.post(
    url="https://openrouter.ai/api/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {cle_api}",
    },
    data=json.dumps({
        "model": "arcee-ai/trinity-large-preview:free",
        "messages": [{"role": "system", "content": "Tu es expert en competences informatiques."},
            {"role": "user", "content": f"{prompt}"}
        ],
        "max_tokens": 512,
        "temperature": 0.1
        }))
    return response.json(), 200

