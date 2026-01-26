from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField
from wtforms.validators import DataRequired
from flask import Blueprint, render_template, url_for
from flask import redirect
import requests
from blueprints.db import get_db
import datetime
from itertools import combinations
import json
from flask_login import login_required, current_user


matching = Blueprint('matching', __name__, template_folder='templates')



class MatchingForm(FlaskForm):
    ChoixMission = SelectField("Choissisez une mission", choices=[], validators=[DataRequired()])
    submit = SubmitField("Lancer le matching")


@matching.route('/matching', methods=['GET','POST'])
@login_required
def Matching():
    form = MatchingForm()
    missions = requests.get(url_for("MissionApi.ApiRecuperationListeMission", _external=True)).json()
    form.ChoixMission.choices = [(str(mission['IdMission']), mission['TitreMission']) for mission in missions]
    

    if form.validate_on_submit():
        id_mission = int(form.ChoixMission.data)
        return redirect(url_for('matching.MatchingResultats', IdMission=id_mission))
    return render_template('matching.html', form = form)

def RecupereJson(ChatResponse):
    try:
        start_index =  ChatResponse.index('{')
        end_index = ChatResponse.rindex('}') + 1
        json_str = ChatResponse[start_index:end_index]
        return json.loads(json_str)
    except (ValueError, json.JSONDecodeError):
        return None 


@matching.route('/MatchingResultats/<int:IdMission>')
@login_required
def MatchingResultats(IdMission):
    InfoMission = requests.get(url_for("MissionApi.ApiRecuperationInfoSurMission", IdMission=IdMission, _external=True)).json()
    
    #initialisation des raisons pour les echecs
    RaisonEchec = {
        'Manque de competences': {},
        'Deadline trop proche': 0,
        'Date non valide': False
    }

    #parsing de la mission
    if not InfoMission:
        return "Mission introuvable", 404
    else:
        DataMission = {
            'Titre': InfoMission['TitreMission'],
            'DescriptionMission': InfoMission['DescriptionMission'],
            'Deadline': InfoMission['Deadline'],
            'ChargeHoraire': InfoMission['ChargeHoraire'],
            'Competences': []
        }
        for Ligne in InfoMission['Competences']:
            DataMission['Competences'].append({
            'IdCompetences': Ligne['IdCompetence'],
            'Nom': Ligne['nom'],
            'Note': Ligne['note']
            })
    #Parsing des intervenants
    InfoIntervenants = requests.get(url_for("api.ApiRecuperationIntervenants", _external=True)).json()
    Intervenants = {}
    for Ligne in InfoIntervenants:
        IdIntervenant = Ligne[0]
        if IdIntervenant not in Intervenants: #(au cas ou comme j'ai un fetchall, peut etre que ca sert a rien) (apres verif c'est exactement ce qu'il se passe donc cette ligne est INDISPENSABLE si vous copiez coller)
            Intervenants[IdIntervenant] = {
                'IdIntervenant': Ligne[0],
                'NomIntervenant': Ligne[1],
                'PrenomIntervenant': Ligne[2],
                'DisponibiliteParSemaine': Ligne[3] if Ligne[3] is not None else 0,
                'EmailIntervenant': Ligne[4],
                'Competences': {}
            }
        if Ligne[5]:
            competence_clean = Ligne[5].strip().lower()
            Intervenants[IdIntervenant]['Competences'][competence_clean] = Ligne[6]
    

    Succes = False #Afin de pouvoir gerer tout les cas
    #Il s'agit dans un premier temps de savoir est ce que cet intervenant peut faire la mission a temps 
    IntervenantsPossibles = [] #tableau contenant les id des intervenants qui sont temporellement apte a faire la mission

    ChargeHoraireTotale = DataMission['ChargeHoraire']
    DeadlineMission = DataMission['Deadline'] 
    NbSemainesRestantes = (datetime.datetime.strptime(DeadlineMission, '%Y-%m-%d') - datetime.datetime.now()).days // 7
    #si je divise la charge par autre chose (comme un groupe de 2) alors il faut penser a est ce que les deux doivent travailler autant ? comment ca se passe car tout travail merite salaire non ?
    #RaisonEchec = {key: [] for key in Raison}
    
    if (datetime.datetime.strptime(DeadlineMission, '%Y-%m-%d') - datetime.datetime.now()).days < 0:
        RaisonEchec['Date non valide'] = True
        return render_template('MatchingResultats.html', results=[], mission=DataMission, raison=RaisonEchec, total_groupes_testes=0)
    
    if NbSemainesRestantes <= 0:
        NbSemainesRestantes = 1 

    
    ChargeHoraireHebdoNecessaire = ChargeHoraireTotale / NbSemainesRestantes
    
    #Verifie que les intervenants peuvent consacrer assez de temps pour finir a temps
    IntervenantsPossibles = []
    CoeeficientEfficacite = [1, 0.9, 0.8, 0.7, 0.6] #Remi bachelet l'a dit 
    CoeficientScore = [1,0.95,0.8,0.7,0.6] #Je voudrais diminuer le score plus il y a des membres pour favoriser les petits groupes
    
    for i in range(1, 6): #On verifie pour des groupes de 1 a 5 intervenants
        for TupleIdIntervenant in combinations(Intervenants.keys(), r=i):
            TempsAConsacrer = 0
            for IdIntervenant in TupleIdIntervenant:
                TempsAConsacrer += int(Intervenants[IdIntervenant]['DisponibiliteParSemaine'])
            if TempsAConsacrer * CoeeficientEfficacite[i-1] >= ChargeHoraireHebdoNecessaire:
                IntervenantsPossibles.append(TupleIdIntervenant)
            else:
                RaisonEchec['Deadline trop proche']+=1
        
    if IntervenantsPossibles == []:
        return render_template('MatchingResultats.html', results=[], mission=DataMission, raison=RaisonEchec, total_groupes_testes=0)
    #Je dois exclure les tuples ou il y a un intervenant qui pourrait le faire seul, la meme logique peut s'appliquer au groupe de 2 qui sont apte a realiser la mission mais qui peuvent donc le faire avec nimporte quel groupe de 3

    IaResponse = requests.post(url_for("ia.ia_chat", IdMission=IdMission, _external=True))
    
    SynonymesCompetences = None
    try:
        response_json = IaResponse.json()
        if isinstance(response_json, dict) and 'choices' in response_json:
             content = response_json['choices'][0]['message']['content']
             SynonymesCompetences = RecupereJson(content)
        elif isinstance(response_json, dict) and 'error' in response_json:
             print(f"IA Error: {response_json['error']}")
        else:
             # Fallback if structure is different or direct JSON
             SynonymesCompetences = RecupereJson(IaResponse.text)
    except Exception as e:
        print(f"Erreur du parsing avec l'IA: {e}")

    if SynonymesCompetences is None:
        SynonymesCompetences = {}
    #On a un probleme de flexibilite donc peut etre vaudrait utiliser l'ia ici ? 
    Selectionne = []
    for IdIntervenantTuple in IntervenantsPossibles:
        ScoreCompetences = 0
        ToutesCompetences = True 
        CompetenceDetails = []
        for CompetenceRequise in DataMission['Competences']:
            NomCompetenceRequise = CompetenceRequise['Nom']
            NoteCompetenceRequise = int(CompetenceRequise['Note'])
            #get permet de recupere la valeur et si elle existe pas ca renvoie l'autre valeur donc 0 ici
            NotesDuGroupe = []
            for IdIntervenant in IdIntervenantTuple:
                NoteIntervenant = int(Intervenants[IdIntervenant]['Competences'].get(NomCompetenceRequise.lower(), 0))
                #On verifie les synonymes
                MaxScoreSynonyme = 0
                competence_clean = NomCompetenceRequise.lower().strip()
                if competence_clean and competence_clean in SynonymesCompetences:
                    for synonyme, similaritescore in SynonymesCompetences[competence_clean]:
                        synonyme_clean = synonyme.lower().strip()
                        if synonyme_clean in Intervenants[IdIntervenant]['Competences']:
                            NoteSynonyme = int(Intervenants[IdIntervenant]['Competences'][synonyme_clean])
                            MaxScoreSynonyme = max(MaxScoreSynonyme, NoteSynonyme * similaritescore)
                
                NotesDuGroupe.append(max(NoteIntervenant, MaxScoreSynonyme))
            
            NoteMaxIntervenant = max(NotesDuGroupe)
            
            CompetenceDetails.append({
                'Competence': NomCompetenceRequise,
                'NoteRequise': NoteCompetenceRequise,
                'NoteAtteinte': NoteMaxIntervenant
                })
            
            ScoreCompetences += NoteMaxIntervenant
            
            if NoteMaxIntervenant < NoteCompetenceRequise:
                
                RaisonEchec['Manque de competences'][NomCompetenceRequise] = RaisonEchec['Manque de competences'].get(NomCompetenceRequise, 0) + 1
                ToutesCompetences = False
                
        if ToutesCompetences:
            # On stocke le score et les infos de tous les intervenants du groupe
            InfosGroupe = [Intervenants[IdIntervenant] for IdIntervenant in IdIntervenantTuple]
            Selectionne.append((ScoreCompetences * CoeficientScore[len(IdIntervenantTuple)-1], InfosGroupe, CompetenceDetails))

    Selectionne.sort(reverse=True, key=lambda x: x[0]) 
    #On verifie que ce n'est pas juste un doublons d'un autre 
    Result = []
    IntervenantVu = []
    
    for score, groupe, CompetenceDetails in Selectionne:

        DejaRetenu = False
        for intervenant in groupe:
            if intervenant['IdIntervenant'] in IntervenantVu:
                DejaRetenu = True
                break
        
        if not DejaRetenu:  
            Result.append((score, groupe, CompetenceDetails))
            for intervenant in groupe:
                IntervenantVu.append(intervenant['IdIntervenant'])
    TotalGroupesTestes = len(IntervenantsPossibles) + RaisonEchec['Deadline trop proche']

    return render_template('MatchingResultats.html', results=Result, mission=DataMission, raison=RaisonEchec, total_groupes_testes=TotalGroupesTestes)

#fact mais le navigateur peut rendre les dictionnaires dans un ordre "random"
