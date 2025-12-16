from flask import Blueprint, render_template, url_for
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired
import requests

projet = Blueprint('projet', __name__, template_folder='templates')

class ProjetForm(FlaskForm):
    nomCommanditaire = StringField("Nom du commanditaire", validators=[DataRequired()])
    nomP = StringField("Nom du projet", validators=[DataRequired()])
    Status = SelectField("Donner le statut du projet", choices = [ ('0',"En cours"),  ('1',"Terminé")] ,validators=[DataRequired()])
    start_date = DateField('Date de début', format='%Y-%m-%d', validators=[DataRequired()])
    end_date = DateField('Date de fin', format='%Y-%m-%d', validators=[DataRequired()])
    submit = SubmitField("Ajouter le projet")
#Classe qui correspond au formulaire de creation de projet

@projet.route('/pc', methods=['GET','POST']) #pour project create
def CreationDeProjet():
    form = ProjetForm()
    
    if form.validate_on_submit():
       donnees = { 'nomCommanditaire': form.nomCommanditaire.data, 'nom': form.nomP.data, 'status' : int(form.Status.data), 'start_date': form.start_date.data.strftime('%Y-%m-%d'), 'end_date': form.end_date.data.strftime('%Y-%m-%d')}
       requests.post(url_for("api.ApiCreationProjet", _external=True), json = donnees) 
    return  render_template('CreationDeProjet.html', form = form)
