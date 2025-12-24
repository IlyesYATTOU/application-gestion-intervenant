from flask import Blueprint, render_template, url_for, redirect, request, flash
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired
import requests
import sqlite3
from datetime import datetime

def get_db():
    db = sqlite3.connect('static/database/BDD_PP2I.db')
    db.row_factory = sqlite3.Row
    return db

projet = Blueprint('projet', __name__, template_folder='templates', static_folder='static')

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
       flash('Projet créé !', 'success')
       return redirect(url_for('projet.Kanban')) 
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

@projet.route('/kanban/<int:id_projet>')
def KanbanClient(id_projet):
    db = get_db()
    c = db.cursor()
    
    # On cherche les informations importantes du projet
    c.execute("""
        SELECT IdProjet, NomProjet, Status, Commanditaire, DateDeFin
        FROM Projet 
        WHERE IdProjet = ?
    """, (id_projet,))
    projet_info = c.fetchone()
    
    # On cherche les informations importantes des jalons du projet
    c.execute("""
        SELECT NomJalons, StatusJalons, DatePrevue, IdJalons
        FROM kanban
        WHERE IdProjet = ?
        ORDER BY StatusJalons ASC, DatePrevue ASC
    """, (id_projet,))
    jalons = c.fetchall()
    db.close()
    
    # On fait 3 listes différentes selon le statut
    jalons_par_statut = {
        'a_faire': [],
        'en_cours': [],
        'termine': []
    }
    
    for jalon in jalons:
        status_value = jalon[1]
        
        jalon_dict = {
            'NomJalons': jalon[0],
            'StatusJalons': status_value,
            'DatePrevue': jalon[2],
            'IdJalons': jalon[3]
        }
        
        # Classifier selon la logique : 0 = à faire, entre 0 et 1 = en cours, 1 = terminé
        if status_value == 0:
            jalons_par_statut['a_faire'].append(jalon_dict)
        elif status_value >= 1:
            jalons_par_statut['termine'].append(jalon_dict)
        else:  # 0 < status_value < 1
            jalons_par_statut['en_cours'].append(jalon_dict)
    
    projet_dict = None
    if projet_info:
        projet_dict = {
            'IdProjet': projet_info[0],
            'NomProjet': projet_info[1],
            'Status': projet_info[2],
            'Commanditaire': projet_info[3],
            'DateDeFin': projet_info[4]
        }
    
    return render_template('kanban_client.html', projet=projet_dict, jalons=jalons_par_statut)

@projet.route('/jalon/edit/<int:id_jalon>', methods=['GET', 'POST'])
def ModifierJalon(id_jalon):
    db = get_db()
    c = db.cursor()
    
    if request.method == 'POST':
        nom = request.form.get('nom')
        status = request.form.get('status')
        date = request.form.get('date')
        
        if status == '0':
            status_jalons = 0.0 # À faire
        elif status == '1':
            status_jalons = 1.0 # Terminé
        elif status == 'en_cours':
            avancement_pct = request.form.get('avancement')
            if avancement_pct:
                status_jalons = int(avancement_pct) / 100.0 # On veut un nombre entre 0 et 1
            else:
                status_jalons = 0.5 # On la choisit par défaut
        else:
            status_jalons = 0.0
        
        c.execute("""
            UPDATE kanban
            SET NomJalons = ?, StatusJalons = ?, DatePrevue = ?
            WHERE IdJalons = ?
        """, (nom, status_jalons, date, id_jalon))
        db.commit()
        
        # On renvoie à nouveau vers le kanban 
        c = db.cursor()
        c.execute("SELECT IdProjet FROM kanban WHERE IdJalons = ?", (id_jalon,))
        projet_id = c.fetchone()[0]
        
        return redirect(url_for('projet.KanbanClient', id_projet=projet_id))
    
    c.execute("SELECT IdJalons, NomJalons, StatusJalons, DatePrevue, IdProjet FROM kanban WHERE IdJalons = ?", (id_jalon,))
    jalon = c.fetchone()
    db.close()
    
    if jalon:
        jalon_dict = {
            'IdJalons': jalon[0],
            'NomJalons': jalon[1],
            'StatusJalons': jalon[2],
            'DatePrevue': jalon[3],
            'IdProjet': jalon[4]
        }
        return render_template('modif_jalon.html', jalon=jalon_dict)
    else:
        return redirect(url_for('projet.Kanban'))

@projet.route('/jalon/delete/<int:id_jalon>')
def SupprimerJalon(id_jalon):
    db = get_db()
    c = db.cursor()

    c.execute("SELECT IdProjet FROM kanban WHERE IdJalons = ?", (id_jalon,))
    result = c.fetchone()
    projet_id = result[0] if result else None
    
    # On delete le jalon
    c.execute("DELETE FROM kanban WHERE IdJalons = ?", (id_jalon,))
    db.commit()
    db.close()
    
    if projet_id:
        return redirect(url_for('projet.KanbanClient', id_projet=projet_id))
    else:
        return redirect(url_for('projet.Kanban'))

@projet.route('/jalon/create/<int:id_projet>', methods=['GET', 'POST'])
def CreerJalon(id_projet):
    db = get_db()
    c = db.cursor()
    
    if request.method == 'POST':
        nom = request.form.get('nom')
        date = request.form.get('date')
        status = request.form.get('status')
        if status == '0':
            status_jalons = 0.0 # À faire
        elif status == '1':
            status_jalons = 1.0 # Terminé
        elif status == 'en_cours':
            avancement_pct = request.form.get('avancement')
            if avancement_pct:
                status_jalons = int(avancement_pct) / 100.0 # On veut un nombre entre 0 et 1
            else:
                status_jalons = 0.5 # On la choisit par défaut
        else:
            status_jalons = 0.0
        
        c.execute("""
            INSERT INTO kanban (NomJalons, StatusJalons, DatePrevue, IdProjet)
            VALUES (?, ?, ?, ?)
        """, (nom, status_jalons, date, id_projet))
        db.commit()
        db.close()
        
        return redirect(url_for('projet.KanbanClient', id_projet=id_projet))
    

    c.execute("SELECT IdProjet, NomProjet FROM Projet WHERE IdProjet = ?", (id_projet,))
    projet = c.fetchone()
    db.close()
    
    if projet:
        projet_dict = {
            'IdProjet': projet[0],
            'NomProjet': projet[1]
        }

        today = datetime.now().strftime('%Y-%m-%d') # Pour remplir automatiquement le formulaire
        return render_template('creer_jalon.html', projet=projet_dict, today=today)
    else:
        return redirect(url_for('projet.Kanban'))