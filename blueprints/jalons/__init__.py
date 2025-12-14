from flask import Blueprint, render_template, url_for
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, IntegerField, SubmitField
from wtforms.validators import DataRequired
import requests

jalons = Blueprint('jalons', __name__, template_folder='templates')

class JalonForm(FlaskForm):
    nomJalon = StringField("Nom du jalon", validators=[DataRequired()])
    idProjet = IntegerField("ID du projet", validators=[DataRequired()])
    statusJalons = SelectField("Statut du jalon", choices=[('0', "En cours"), ('1', "Terminé")], validators=[DataRequired()])
    submit = SubmitField("Ajouter le jalon")

@jalons.route('/jc', methods=['GET', 'POST'])  # jalon create
def CreationDeJalon():
    form = JalonForm()
    
    if form.validate_on_submit():
        donnees = {
            'nom': form.nomJalon.data,
            'idProjet': form.idProjet.data,
            'status': int(form.statusJalons.data)
        }
        requests.post(url_for("api.ApiCreationJalon", _external=True), json=donnees)
    return render_template('CreationDeJalon.html', form=form)
