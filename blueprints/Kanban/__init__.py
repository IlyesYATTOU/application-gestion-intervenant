from flask import Blueprint, render_template, request, redirect, url_for
from blueprints.db import get_db
from datetime import datetime

kanban = Blueprint('kanban', __name__, template_folder='templates')


@kanban.route('/kanban/<int:id_projet>')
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

@kanban.route('/jalon/edit/<int:id_jalon>', methods=['GET', 'POST'])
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
        c.execute("SELECT IdProjet FROM kanban WHERE IdJalons = ?", (id_jalon,))
        projet_id = c.fetchone()[0]
        
        return redirect(url_for('kanban.KanbanClient', id_projet=projet_id))
    
    c.execute("SELECT IdJalons, NomJalons, StatusJalons, DatePrevue, IdProjet FROM kanban WHERE IdJalons = ?", (id_jalon,))
    jalon = c.fetchone()
    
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
        return redirect(url_for('projet.AfficherProjets'))

@kanban.route('/jalon/delete/<int:id_jalon>')
def SupprimerJalon(id_jalon):
    db = get_db()
    c = db.cursor()

    c.execute("SELECT IdProjet FROM kanban WHERE IdJalons = ?", (id_jalon,))
    result = c.fetchone()
    projet_id = result[0] if result else None
    
    # On delete le jalon
    c.execute("DELETE FROM kanban WHERE IdJalons = ?", (id_jalon,))
    db.commit()
    
    if projet_id:
        return redirect(url_for('kanban.KanbanClient', id_projet=projet_id))
    else:
        return redirect(url_for('projet.AfficherProjets'))

@kanban.route('/jalon/create/<int:id_projet>', methods=['GET', 'POST'])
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
        
        return redirect(url_for('kanban.KanbanClient', id_projet=id_projet))
    

    c.execute("SELECT IdProjet, NomProjet FROM Projet WHERE IdProjet = ?", (id_projet,))
    projet_res = c.fetchone()
    
    if projet_res:
        projet_dict = {
            'IdProjet': projet_res[0],
            'NomProjet': projet_res[1]
        }

        today = datetime.now().strftime('%Y-%m-%d') # Pour remplir automatiquement le formulaire
        return render_template('creer_jalon.html', projet=projet_dict, today=today)
    else:
        return redirect(url_for('projet.AfficherProjets'))