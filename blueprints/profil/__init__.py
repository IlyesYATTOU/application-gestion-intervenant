from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from blueprints.db import get_db

from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Email

profil = Blueprint('profil', __name__, template_folder='templates')

#wtform
class modifprofil(FlaskForm):
    nom = StringField('Nom', validators=[DataRequired()])
    prenom = StringField('Prénom', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])

@profil.route('/profil', methods=['GET', 'POST'])
@login_required # à mettre pour truc restreint
def profil_page():
    if request.method == 'POST':
        #jsp
        return redirect(url_for('profil.profil_page'))

    return render_template('profil.html', form=modifprofil())