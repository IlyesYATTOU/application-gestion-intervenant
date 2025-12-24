from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField
from wtforms.validators import DataRequired
from flask import Blueprint, render_template, url_for
import requests



matching = Blueprint('matching', __name__, template_folder='templates')



class MatchingForm(FlaskForm):
    Titre = SelectField("Choissisez une mission", choices=[], validators=[DataRequired()])
    submit = SubmitField("Lancer le matching")


@matching.route('/matching', methods=['GET','POST'])
def Matching():
    form = MatchingForm()
    missions = requests.get(url_for("api.ApiRecuperationListeMission", _external=True)).json()
    form.Titre.choices = [(str(mission[0]), mission[1]) for mission in missions]
    

    if form.validate_on_submit():
        # Logique de matching ici
    
        return render_template('matching.html', form = form)
    return render_template('matching.html', form = form)