from flask import Blueprint, render_template, url_for, redirect
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired
import requests
import sqlite3

def get_db():
    db = sqlite3.connect('static/database/BDD_PP2I.db')
    db.row_factory = sqlite3.Row
    return db

projet = Blueprint('projet', __name__, template_folder='templates')

class ProjetForm(FlaskForm):
    nomCommanditaire = StringField("Nom du commanditaire", validators=[DataRequired()])
    nomP = StringField("Nom du projet", validators=[DataRequired()])
    Status = SelectField("Donner le statut du projet", choices = [ ('0',"En cours"),  ('1',"Terminé")] ,validators=[DataRequired()])
    end_date = DateField('Date de fin', format='%Y-%m-%d', validators=[DataRequired()])
    submit = SubmitField("Ajouter le projet")
#Classe qui correspond au formulaire de creation de projet

@projet.route('/pc', methods=['GET', 'POST'])
def CreationDeProjet():
    form = ProjetForm()
    
    if form.validate_on_submit():
       donnees = { 'nomCommanditaire': form.nomCommanditaire.data, 'nom': form.nomP.data, 'status' : int(form.Status.data), 'end_date': form.end_date.data.strftime('%Y-%m-%d')}
       requests.post(url_for("api.ApiCreationProjet", _external=True), json = donnees)
       return redirect(url_for('projet.Kanban')) 
        # A voir si on préfère aller à l'accueil
    return  render_template('CreationDeProjet.html', form = form)

@projet.route('/afficher_projets')
def AfficherProjets():
    db = get_db()
    c = db.cursor()
    c.execute("""
        SELECT IdProjet, NomProjet, Status, Commanditaire, DateDeFin
        FROM Projet 
        ORDER BY Status ASC, DateDeFin ASC
    """)
    projets = c.fetchall()
    db.close()
    
    projets_list = []
    for projet in projets:
        projets_list.append({
            'IdProjet': projet[0],
            'NomProjet': projet[1],
            'Status': projet[2],
            'Commanditaire': projet[3],
            'DateDeFin': projet[4]
        })
    
    return render_template('affichage_projet.html', projets=projets_list)

@projet.route('/afficher_projets/<commanditaire>')
def AfficherProjetsClient(commanditaire):
    db = get_db()
    c = db.cursor()
    c.execute("""
        SELECT IdProjet, NomProjet, Status, Commanditaire, DateDeFin
        FROM Projet 
        WHERE Commanditaire = ?
        ORDER BY Status ASC, DateDeFin ASC
    """, (commanditaire,))
    projets = c.fetchall()
    db.close()
    
    projets_list = []
    for projet in projets:
        projets_list.append({
            'IdProjet': projet[0],
            'NomProjet': projet[1],
            'Status': projet[2],
            'Commanditaire': projet[3],
            'DateDeFin': projet[4]
        })
    
    return render_template('affichage_projet.html', projets=projets_list, client_name=commanditaire)

@projet.route('/kanban')
def Kanban():
    db = get_db()
    c = db.cursor()
    c.execute("""
        SELECT IdProjet, NomProjet, Status, Commanditaire, DateDeFin
        FROM Projet 
        ORDER BY Status ASC, DateDeFin ASC
    """)
    projets = c.fetchall()
    db.close()
    
    projets_list = []
    for projet in projets:
        projets_list.append({
            'IdProjet': projet[0],
            'NomProjet': projet[1],
            'Status': projet[2],
            'Commanditaire': projet[3],
            'DateDeFin': projet[4]
        })
    
    return render_template('kanban.html', projets=projets_list)

@projet.route('/kanban/<commanditaire>')
def KanbanClient(commanditaire):
    db = get_db()
    c = db.cursor()
    c.execute("""
        SELECT IdProjet, NomProjet, Status, Commanditaire, DateDeFin
        FROM Projet 
        WHERE Commanditaire = ?
        ORDER BY Status ASC, DateDeFin ASC
    """, (commanditaire,))
    projets = c.fetchall()
    db.close()
    
    projets_list = []
    for projet in projets:
        projets_list.append({
            'IdProjet': projet[0],
            'NomProjet': projet[1],
            'Status': projet[2],
            'Commanditaire': projet[3],
            'DateDeFin': projet[4]
        })
    
    return render_template('kanban_client.html', projets=projets_list, client_name=commanditaire)