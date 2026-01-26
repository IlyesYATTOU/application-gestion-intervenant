from flask import Blueprint, render_template, url_for, redirect, request, flash, jsonify
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired
import requests
import sqlite3
from blueprints.db import get_db
from datetime import datetime
from flask_login import login_required, current_user


kanban = Blueprint('kanban', __name__, template_folder='templates')

# On affiche le kanban d'un projet
@kanban.route('/kanban/<int:id_projet>')
@login_required
def KanbanProjet(id_projet):
    try:
        response = requests.get(url_for('api.ApiKanbanProjet', id_projet=id_projet, _external=True))
        if response.status_code == 200:
            data = response.json()
            return render_template('kanban_projet.html', projet=data['projet'], jalons=data['jalons'])
        else:
            flash('Erreur lors de la récupération du kanban', 'danger')
            return redirect(url_for('home.accueil', id_projet=id_projet))
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'danger')
        return redirect(url_for('home.accueil', id_projet=id_projet))
    
# On modifie un jalon
@kanban.route('/jalon/edit/<int:id_jalon>', methods=['GET', 'POST'])
@login_required
def ModifierJalon(id_jalon):
    # Pour la méthode POST
    if request.method == 'POST':
        try:
            nom = request.form.get('nom')
            status = request.form.get('status')
            date = request.form.get('date')
            avancement = request.form.get('avancement')
            
            donnees = {
                'nom': nom,
                'status': status,
                'date': date,
                'avancement': avancement
            }
            
            response = requests.post(url_for('api.ApiModifierJalon', id_jalon=id_jalon, _external=True), json=donnees)
            
            if response.status_code == 200:
                data = response.json()
                flash('Jalon modifié !', 'success')
                return redirect(url_for('kanban.KanbanProjet', id_projet=data['IdProjet']))
            else:
                flash('Erreur lors de la modification du jalon', 'danger')
                return redirect(url_for('kanban.KanbanProjet', id_projet=request.form.get('id_projet')))
        except Exception as e:
            flash(f'Erreur: {str(e)}', 'danger')
            return redirect(url_for('kanban.KanbanProjet', id_projet=request.form.get('id_projet')))
    
    # Pour la méthode GET
    try:
        response = requests.get(url_for('api.ApiGetJalon', id_jalon=id_jalon, _external=True))
        if response.status_code == 200:
            jalon = response.json()
            return render_template('modif_jalon.html', jalon=jalon)
        else:
            flash('Jalon non trouvé', 'danger')
            return redirect(url_for('kanban.KanbanProjet', id_projet=request.args.get('id_projet')))
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'danger')
        return redirect(url_for('kanban.KanbanProjet', id_projet=request.args.get('id_projet')))

# On supprime un jalon
@kanban.route('/jalon/delete/<int:id_jalon>')
@login_required
def SupprimerJalon(id_jalon):
    try:
        response = requests.delete(url_for('api.ApiSupprimerJalon', id_jalon=id_jalon, _external=True))
        
        if response.status_code == 200:
            data = response.json()
            flash('Jalon supprimé !', 'success')
            return redirect(url_for('kanban.KanbanProjet', id_projet=data['IdProjet']))
        elif response.status_code == 404:
            flash('Jalon non trouvé', 'danger')
            return redirect(url_for('kanban.KanbanProjet', id_projet=request.args.get('id_projet')))
        else:
            flash('Erreur lors de la suppression du jalon', 'danger')
            return redirect(url_for('kanban.KanbanProjet', id_projet=request.args.get('id_projet')))
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'danger')
        return redirect(url_for('kanban.KanbanProjet', id_projet=request.args.get('id_projet')))

# On crée un jalon
@kanban.route('/jalon/create/<int:id_projet>', methods=['GET', 'POST'])
@login_required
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
        
        return redirect(url_for('kanban.KanbanProjet', id_projet=id_projet))
    

    c.execute("SELECT IdProjet, NomProjet FROM Projet WHERE IdProjet = ?", (id_projet,))
    projet_res = c.fetchone()
    c.close()
    if projet_res:
        projet_dict = {
            'IdProjet': projet_res[0],
            'NomProjet': projet_res[1]
        }

        today = datetime.now().strftime('%Y-%m-%d') # Pour remplir automatiquement le formulaire
        return render_template('creer_jalon.html', projet=projet_dict, today=today)
    else:
        return redirect(url_for('kanban.KanbanProjet', id_projet=id_projet))