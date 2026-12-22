from flask import Blueprint, Response, flash, render_template, request, url_for
import requests
from datetime import datetime
from flask_login import login_required
from blueprints.api import ApiExportMission, ApiUploadMission


mission = Blueprint('mission', __name__, template_folder='templates')

@mission.route('/HistoriqueMission') 
@login_required
def historique():
    missions = requests.get(url_for('api.ApiHistoriqueMission', _external=True)).json()
    return render_template("HistoriqueMission.html", missions=missions)

@mission.route('/file_uploadmission', methods=['GET', 'POST'])
@login_required
def file_uploadmission():
    file = request.files.get("file")
    if not file:
        if request.method == 'POST':
            flash("Aucun fichier fourni", "error")
    else:
        data = ApiUploadMission(file)[0].get_json()
        if data.get("success"):
            flash(data.get("message", "Succès"), "success")
        else:
            flash(data.get("message", "Erreur"), "error")
    return render_template('import_export.html') 

@mission.route('/file_importmission', methods=['GET'])  
@login_required
def file_importmission():
    date = datetime.today().strftime('%Y-%m-%d')
    # BOM pour qu'Excel reconnaisse l'UTF-8
    return Response(
        ApiExportMission().encode('utf-8-sig'),
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename=Missions_{date}.csv'},
    )

@mission.route('/GestionMissions', methods=['GET'])
@login_required
def GestionMissions():
    return render_template('GestionMission.html')
