from flask import Blueprint, render_template, url_for, redirect, flash
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DateField, SubmitField, FieldList, Num FormField
from wtforms.validators import DataRequired
import requests

mission = Blueprint('mission', __name__, template_folder='templates')


class CompetencesRequises(Form):
    nom = StringField("Competences Requises", validators=[DataRequired()])
    note = StringField("Note /10", validators=[DataRequired()])
#je separe en deux partie pour pouvoir gerer le fait qu'il y ait plusieurs competences par projet sans savoir combien mais
#aussi qu'il faut que je puisse ajouter la competences si jamais elle n'existe pas deja dans la bdd
class MissionForm(FlaskForm):
    Titre = StringField("Titre de la mission", validators=[DataRequired()])
    CompetencesRequises = FieldList(FormField(CompetencesRequises), min_entries=1 label='Competences Requises')
    Deadline = DateField('Date de début', format='%Y-%m-%d', validators=[DataRequired()])
    ChargeHoraire = ("Charge Horaire", validators=[DataRequired()])
    submit = SubmitField("Ajouter le projet")
#Classe qui correspond au formulaire de creation de projet

@mission.route('/CreationMission', methods=['GET','POST']) 
def CreationDeMission():
    form = MissionForm()
    if form.validate_on_submit():
       donnees = { 'Titre': form.Titre.data, 'ChargeHoraire' : int(form.ChargeHoraire.data), 'Deadline': form.Deadline.data.strftime('%Y-%m-%d')}
       requests.post(url_for("api.ApiCreationMission", _external=True), json = donnees)
       flash('Projet créé !', 'success')
       return redirect(url_for('mission.CreationDeMission'))
    return  render_template('CreationDeMission.html', form = form)