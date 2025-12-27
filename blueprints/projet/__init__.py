from flask import Blueprint, render_template, url_for, redirect, request, flash, jsonify
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired
import requests
import sqlite3
from datetime import datetime
from blueprints.db import get_db

projet = Blueprint('projet', __name__, template_folder='templates', static_folder='static')

class ProjetForm(FlaskForm):
    nomCommanditaire = StringField("Nom du commanditaire", validators=[DataRequired()])
    nomP = StringField("Nom du projet", validators=[DataRequired()])
    Status = SelectField("Donner le statut du projet", choices = [ ('0',"En cours"),  ('1',"Terminé")] ,validators=[DataRequired()])
    date_creation = DateField('Date de création', format='%Y-%m-%d', validators=[DataRequired()])
    submit = SubmitField("Ajouter le projet")
#Classe qui correspond au formulaire de creation de projet

@projet.route('/pc', methods=['GET', 'POST'])
def CreationDeProjet():
    form = ProjetForm()
    
    if form.validate_on_submit():
       donnees = { 'nomCommanditaire': form.nomCommanditaire.data, 'nom': form.nomP.data, 'status' : int(form.Status.data), 'DateDeCreation': form.date_creation.data.strftime('%Y-%m-%d')}
       requests.post(url_for("api.ApiCreationProjet", _external=True), json = donnees)
       flash('Projet créé !', 'success')
       return redirect(url_for('projet.Kanban')) 
    return  render_template('CreationDeProjet.html', form = form)

# On affiche tous les projets
@projet.route('/afficher_projets')
def AfficherProjets():
    try:
        response = requests.get(url_for('api.ApiAfficherProjets', _external=True))
        if response.status_code == 200:
            projets = response.json()
            return render_template('affichage_projet.html', projets=projets)
        else:
            flash('Erreur lors de la récupération des projets', 'danger')
            return redirect(url_for('projet.CreationDeProjet'))
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'danger')
        return redirect(url_for('projet.CreationDeProjet'))

# On affiche les projets d'un client spécifique
@projet.route('/afficher_projets/<commanditaire>')
def AfficherProjetsClient(commanditaire):
    try:
        response = requests.get(url_for('api.ApiAfficherProjets', _external=True))
        if response.status_code == 200:
            tous_projets = response.json()
            # Filtrer les projets par nom du client
            projets = [p for p in tous_projets if p['NomClient'] == commanditaire]
            return render_template('affichage_projet.html', projets=projets, client_name=commanditaire)
        else:
            flash('Erreur lors de la récupération des projets', 'danger')
            return redirect(url_for('projet.CreationDeProjet'))
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'danger')
        return redirect(url_for('projet.CreationDeProjet'))


    # Pour la méthode POST
    if request.method == 'POST':
        try:
            nom = request.form.get('nom')
            date = request.form.get('date')
            status = request.form.get('status')
            avancement = request.form.get('avancement')
            
            donnees = {
                'nom': nom,
                'date': date,
                'status': status,
                'avancement': avancement
            }
            
            response = requests.post(url_for('api.ApiCreerJalon', id_projet=id_projet, _external=True), json=donnees)
            
            if response.status_code == 201:
                flash('Jalon créé !', 'success')
                return redirect(url_for('projet.KanbanClient', id_projet=id_projet))
            else:
                flash('Erreur lors de la création du jalon', 'danger')
                return redirect(url_for('projet.KanbanClient', id_projet=id_projet))
        except Exception as e:
            flash(f'Erreur: {str(e)}', 'danger')
            return redirect(url_for('projet.KanbanClient', id_projet=id_projet))
    
    # Pour la méthode GET
    try:
        response = requests.get(url_for('api.ApiKanbanClient', id_projet=id_projet, _external=True))
        if response.status_code == 200:
            data = response.json()
            projet_dict = data['projet']
            
            projet_dict = {
                'IdProjet': projet_dict['IdProjet'],
                'NomProjet': projet_dict['NomProjet']
            }
            
            today = datetime.now().strftime('%Y-%m-%d')
            return render_template('creer_jalon.html', projet=projet_dict, today=today)
        else:
            flash('Projet non trouvé', 'danger')
            return redirect(url_for('projet.AfficherProjets'))
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'danger')
        return redirect(url_for('projet.AfficherProjets'))