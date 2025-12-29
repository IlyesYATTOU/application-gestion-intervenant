from flask import Blueprint, render_template, url_for, redirect, flash
from flask_wtf import FlaskForm
from wtforms import StringField, DateField, SubmitField, FieldList, FormField, IntegerField, SelectField
from wtforms.form import Form
from wtforms.validators import DataRequired
import requests

mission = Blueprint('mission', __name__, template_folder='templates')


class CompetencesRequises(Form):
    nom = StringField("Nom de la competence", validators=[DataRequired()])
    note = IntegerField("Note /10", validators=[DataRequired()])
#je separe en deux partie pour pouvoir gerer le fait qu'il y ait plusieurs competences par projet sans savoir combien mais
#aussi qu'il faut que je puisse ajouter la competences si jamais elle n'existe pas deja dans la bdd
class MissionForm(FlaskForm):
    Titre = StringField("Titre de la mission", validators=[DataRequired()])
    Description = StringField("Description de la mission", validators=[DataRequired()])
    CompetencesRequises = FieldList(FormField(CompetencesRequises), min_entries=1, label='Competences Requises')
    Deadline = DateField('Deadline', format='%Y-%m-%d', validators=[DataRequired()])
    ChargeHoraire = IntegerField("Charge Horaire Totale", validators=[DataRequired()])
    Client = SelectField("Commanditaire", choices=[], validators=[DataRequired()])
    submit = SubmitField("Ajouter la mission")
#Classe qui correspond au formulaire de creation de projet

@mission.route('/CreationMission', methods=['GET','POST']) 
def CreationDeMission():
    form = MissionForm()
    clients = requests.get(url_for("api.ApiRecuperationClients", _external=True)).json()
    # value = IdClient (string), label = NomClient
    form.Client.choices = [(str(client[0]), client[1]) for client in clients]
    
    if form.validate_on_submit():
       donnees = {
           'Titre': form.Titre.data,
           'Description': form.Description.data,
           'Deadline': form.Deadline.data.strftime('%Y-%m-%d'),
              'IdClient': int(form.Client.data),
              'ChargeHoraire': form.ChargeHoraire.data,
           'competences': [comp for comp in form.CompetencesRequises.data],
        }

       competencesBdd = requests.get(url_for("api.ApiRecuperationCompetences", _external=True)).json()
       for competence in donnees['competences']:
           if [competence['nom']] not in competencesBdd:
               requests.post(url_for("api.ApiCreationCompetence", _external=True), json = {'nom': competence['nom']})

       requests.post(url_for("api.ApiCreationMission", _external=True), json = donnees)
       flash('Mission créé !', 'success')
       return redirect(url_for('matching.Matching'))
    return  render_template('CreationDeMission.html', form = form)

@mission.route('/HistoriqueMission') 
def historique():
    reponse = requests.get(url_for('api.ApiHistoriqueMission', _external=True))
    missions=[]
    if reponse.status_code==200:
        missions=reponse.json()
    return render_template("HistoriqueMission.html", missions=missions)