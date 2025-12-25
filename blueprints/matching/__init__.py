from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField
from wtforms.validators import DataRequired
from flask import Blueprint, render_template, url_for
from flask import request, redirect, flash
import requests
from blueprints.db import get_db
import datetime
from itertools import combinations

matching = Blueprint('matching', __name__, template_folder='templates')



class MatchingForm(FlaskForm):
    ChoixMission = SelectField("Choissisez une mission", choices=[], validators=[DataRequired()])
    submit = SubmitField("Lancer le matching")


@matching.route('/matching', methods=['GET','POST'])
def Matching():
    form = MatchingForm()
    missions = requests.get(url_for("api.ApiRecuperationListeMission", _external=True)).json()
    form.ChoixMission.choices = [(str(mission[0]), mission[1]) for mission in missions]
    

    if form.validate_on_submit():
        id_mission = int(form.ChoixMission.data)
        return redirect(url_for('matching.MatchingResultats', IdMission=id_mission))
    return render_template('matching.html', form = form)



@matching.route('/MatchingResultats/<int:IdMission>')
def MatchingResultats(IdMission):
    InfoMission = requests.get(url_for("api.ApiRecuperationInfoSurMission", IdMission=IdMission, _external=True)).json()


    DataMission = {
        'Titre': InfoMission[0][0],
        'DescriptionMission': InfoMission[0][1],
        'Deadline': InfoMission[0][2],
        'ChargeHoraire': InfoMission[0][3],
        'Competences': []
    }
    for Ligne in InfoMission:
        DataMission['Competences'].append({'IdCompetences': Ligne[4],'Nom': Ligne[6], 'Note': Ligne[5]})
    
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
            Intervenants[IdIntervenant]['Competences'][Ligne[5]]=Ligne[6]

    Succes = False #Afin de pouvoir gerer tout les cas
    #Il s'agit dans un premier temps de savoir est ce que cet intervenant peut faire la mission a temps 
    IntervenantsPossibles = [] #tableau contenant les id des intervenants qui sont temporellement apte a faire la mission

    ChargeHoraireTotale = DataMission['ChargeHoraire']
    DeadlineMission = DataMission['Deadline'] 
    NbSemainesRestantes = (datetime.datetime.strptime(DeadlineMission, '%Y-%m-%d') - datetime.datetime.now()).days // 7
    #si je divise la charge par autre chose (comme un groupe de 2) alors il faut penser a est ce que les deux doivent travailler autant ? comment ca se passe car tout travail merite salaire non ?
    
    if NbSemainesRestantes <= 0:
        NbSemainesRestantes = 1 
    
    ChargeHoraireHebdoNecessaire = ChargeHoraireTotale / NbSemainesRestantes
    
    #Verifie que les intervenants peuvent consacrer assez de temps pour finir a temps
    IntervenantsPossibles = []
    CoeeficientEfficacite = [1, 0.9, 0.8, 0.7, 0.6] #Remi bachelet l'a dit 
    CoeficientScore = [1,0.95,0.9,0.85,0.8]
    
    for i in range(1, 6): #On verifie pour des groupes de 1 a 5 intervenants
        for TupleIdIntervenant in combinations(Intervenants.keys(), r=i):
            TempsAConsacrer = 0
            for IdIntervenant in TupleIdIntervenant:
                TempsAConsacrer += Intervenants[IdIntervenant]['DisponibiliteParSemaine']
            if TempsAConsacrer * CoeeficientEfficacite[i-1] >= ChargeHoraireHebdoNecessaire:
                IntervenantsPossibles.append(TupleIdIntervenant)


    #On a un probleme de flexibilite donc peut etre vaudrait utiliser l'ia ici ? 
    Selectionne = []
    for IdIntervenantTuple in IntervenantsPossibles:
        ScoreCompetences = 0
        ToutesCompetences = True 
        for CompetenceRequise in DataMission['Competences']:
            NomCompetenceRequise = CompetenceRequise['Nom']
            NoteCompetenceRequise = int(CompetenceRequise['Note'])

                #get permet de recupere la valeur et si elle existe pas ca renvoie l'autre valeur donc 0 ici
            NotesDuGroupe = [int(Intervenants[IdIntervenant]['Competences'].get(NomCompetenceRequise, 0)) for IdIntervenant in IdIntervenantTuple]
            NoteMaxIntervenant = max(NotesDuGroupe)
            
                
            if NoteMaxIntervenant >= NoteCompetenceRequise:
                ScoreCompetences += (NoteMaxIntervenant - NoteCompetenceRequise) + 1 
            else:
                ToutesCompetences = False

        if ToutesCompetences:
            # On stocke le score et les infos de tous les intervenants du groupe
            InfosGroupe = [Intervenants[IdIntervenant] for IdIntervenant in IdIntervenantTuple]
            Selectionne.append((ScoreCompetences * CoeficientScore[len(IdIntervenantTuple)-1], InfosGroupe))

    Selectionne.sort(reverse=True, key=lambda x: x[0]) 
    Result = Selectionne


    return render_template('MatchingResultats.html', results=Result, mission=DataMission)

#fact mais le navigateur peut rendre les dictionnaires dans un ordre "random"