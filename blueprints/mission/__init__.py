from flask import Blueprint, render_template, url_for, redirect, flash
from flask_wtf import FlaskForm
from wtforms import StringField, DateField, SubmitField, FieldList, FormField, IntegerField, SelectField
from wtforms.form import Form
from wtforms.validators import DataRequired
import requests

mission = Blueprint('mission', __name__, template_folder='templates')



@mission.route('/GestionMissions', methods=['GET'])
def GestionMissions():
    missions = requests.get(url_for("MissionApi.ApiRecuperationListeMission", _external=True)).json()
    print(missions)
    return render_template('GestionMission.html', missions=missions)