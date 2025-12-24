from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField
from wtforms.validators import DataRequired
from flask import Blueprint, render_template, url_for
from flask import request, redirect, flash
import requests
from blueprints.db import get_db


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
        DataMission['Competences'].append({'IdCompetences': Ligne[4],'Nom': Ligne[5], 'Note': Ligne[6]})
    


    results = 0
    return DataMission

#fact mais le navigateur peut rendre les dictionnaires dans un ordre "random"