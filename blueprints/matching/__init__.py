from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField
from wtforms.validators import DataRequired
from flask import Blueprint, render_template, url_for
from flask import request, redirect, flash
import requests
from blueprints.db import get_db
import datetime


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
    #Il s'agit dans un premier temps de savoir est ce que cet intervenant peut faire la mission a temps 
    IntervenantsPossibles = [] #tableau contenant les id des intervenants qui sont temporellement apte a faire la mission

    ChargeHoraireTotale = DataMission['ChargeHoraire']
    DeadlineMission = DataMission['Deadline'] 
    NbSemainesRestantes = (datetime.datetime.strptime(DeadlineMission, '%Y-%m-%d') - datetime.datetime.now()).days // 7
    
    if NbSemainesRestantes <= 0:
        NbSemainesRestantes = 1 
        
    ChargeHoraireHebdoNecessaire = ChargeHoraireTotale / NbSemainesRestantes
    
    #Verifie que les intervenants peuvent consacrer assez de temps pour finir a temps
    for IdIntervenant in Intervenants:
        TempsAConsacrer = Intervenants[IdIntervenant]['DisponibiliteParSemaine']
        if TempsAConsacrer >= ChargeHoraireHebdoNecessaire:
            IntervenantsPossibles.append(IdIntervenant)


    #Algorithme de scoring (J'ai un probleme de flexibilite peut etre utiliser l'ia ici ?)
    Selectionne = []
    for IdIntervenant in IntervenantsPossibles:
        ScoreCompetences = 0
        ToutesCompetences = True 
        for CompetenceRequise in DataMission['Competences']:
            NomCompetenceRequise = CompetenceRequise['Nom']
            NoteCompetenceRequise = int(CompetenceRequise['Note']) if CompetenceRequise['Note'] is not None else 0
            if NomCompetenceRequise in Intervenants[IdIntervenant]['Competences']:
                NoteIntervenant = int(Intervenants[IdIntervenant]['Competences'][NomCompetenceRequise]) if Intervenants[IdIntervenant]['Competences'][NomCompetenceRequise] is not None else 0
                if NoteIntervenant >= NoteCompetenceRequise:
                    ScoreCompetences += (NoteIntervenant - NoteCompetenceRequise) + 1 # Valorise si on a plus de competences que requises
                else:
                    ToutesCompetences = False
            else:
                ToutesCompetences = False

        if ToutesCompetences:
            Selectionne.append((ScoreCompetences, Intervenants[IdIntervenant]))

    Selectionne.sort(reverse=True, key=lambda x: x[0]) 
    Result = Selectionne


    return render_template('MatchingResultats.html', results=Result, mission=DataMission)

#fact mais le navigateur peut rendre les dictionnaires dans un ordre "random"