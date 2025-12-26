from flask import Blueprint, render_template, url_for, redirect, flash
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired
import requests

projet = Blueprint('projet', __name__, template_folder='templates', static_folder='static')

class ProjetForm(FlaskForm):
    nomP = StringField("Nom du projet", validators=[DataRequired()])
    Status = SelectField("Donner le statut du projet", choices = [ ('0',"En cours"),  ('1',"Terminé")] ,validators=[DataRequired()])
    start_date = DateField('Date de début', format='%Y-%m-%d', validators=[DataRequired()])
    submit = SubmitField("Ajouter le projet")
#Classe qui correspond au formulaire de creation de projet

@projet.route('/pc', methods=['GET','POST']) #pour project create
def CreationDeProjet():
    ListeProjet = requests.get(url_for("api.ApiRecuperationInfoProjet", _external=True)).json()
    form = ProjetForm()
    
    if form.validate_on_submit():
       donnees = { 'nom': form.nomP.data, 'status' : int(form.Status.data), 'start_date': form.start_date.data.strftime('%Y-%m-%d')}
       requests.post(url_for("api.ApiCreationProjet", _external=True), json = donnees)
       flash('Projet créé !', 'success')
       return redirect(url_for('projet.CreationDeProjet'))
    return  render_template('CreationDeProjet.html', form = form, ListeProjet = ListeProjet)
