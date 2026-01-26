import requests
import json
from flask import Blueprint, request, jsonify, url_for

ia = Blueprint("ia", __name__,url_prefix="/api/ia")


@ia.route('/SynonymeCompetences/<int:IdMission>', methods=['POST', 'GET']) #on se propose d'utiliser l'ia pour le matching
def ia_chat(IdMission):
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
        ligne[5].lower()
        for ligne in intervenants
        if ligne[5]
    })

    DescriptionMission = mission['DescriptionMission']
    if not mission or 'Competences' not in mission:
        return jsonify({"error": "Mission invalide"}), 400
    

    prompt = f"""Tu es un expert IT
    ton role est de : avec les competences requirses {CompetencesRequises} par la mission et les competences des intervenants {CompetencesIntervenants} de proposer des synonyyme des competences requises qui pourrait etre existante dans les intervenants
    tu t'assureras de suivre absolument ces regles : 
    - repondre en format json
    - ne pas ajouter de competences qui n'ont pas ete demandees
    - ne pas ajouter de commentaires supplementaires
    - ne pas reformuler les competences requises
    - Pour chaque compétence dans la mission, donne-moi une liste de synonymes ou compétences proches que pourrait avoir un intervenant.
    - Inclure toutes les compétences techniques les plus directement liées.
    - Par exemple, pour "Machine Learning", inclure "Python" et "R" si pertinentes.

    Je souhaite en plus que tu ajoutes un score de similarite entre 0 et 1 entre chaque competence en prennant en compte le contexte informatique de la mission qui a pour description :
    {DescriptionMission}
    format attendu :
        {{   
            "python": [
                ["competence1", score de similarite entre 0 et 1],
                ["competence2", score de similarite entre 0 et 1],
                ...],
            "javascript": [['js', 1], ['nodejs', 0.7], ['reactjs', 0.9]]
            
        }}
    """
    
    response = requests.post(
    url="https://openrouter.ai/api/v1/chat/completions",
    headers={
        "Authorization": "Bearer CLE_API_SUPPRIMEE",
    },
    data=json.dumps({
        "model": "mistralai/devstral-2512:free",
        "messages": [{"role": "system", "content": "Tu es expert en competences informatiques."},
            {"role": "user", "content": f"{prompt}"}
        ],
        "max_tokens": 512,
        "temperature": 0.1
        }))
    return response.json(), 200

