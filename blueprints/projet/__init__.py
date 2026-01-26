from flask import Blueprint, render_template, url_for, redirect, flash
from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DateField, SubmitField, SelectMultipleField
from wtforms.widgets import ListWidget, CheckboxInput
from wtforms.validators import DataRequired, ValidationError
import requests
from flask_login import login_required, current_user


projet = Blueprint('projet', __name__, template_folder='templates', static_folder='static')

def at_least_one(form, field):
    if not field.data:
        raise ValidationError("Veuillez sélectionner au moins un intervenant.")

class ProjetForm(FlaskForm):
    nomCommanditaire = StringField("Nom du commanditaire")
    nomP = StringField("Nom du projet", validators=[DataRequired()])
    Status = SelectField("Donner le statut du projet", choices = [ ('0',"En cours"),  ('1',"Terminé")] ,validators=[DataRequired()])
    start_date = DateField('Date de début', format='%Y-%m-%d', validators=[DataRequired()])
    IdClient = SelectField("Client", validators=[DataRequired()])
    IdIntervenant = SelectMultipleField(
        "Intervenant",  
        widget=ListWidget(prefix_label=False), 
        option_widget=CheckboxInput()
    )
    submit = SubmitField("Ajouter le projet")
#Classe qui correspond au formulaire de creation de projet



@projet.route('/projet', methods=['GET'])
@login_required
def ListeProjets():
    ListeProjet = requests.get(url_for("api.ApiRecuperationInfoProjet", _external=True)).json()
    form = ProjetForm()
    form.IdClient.choices = [(str(client[0]), client[1]) for client in requests.get(url_for("api.ApiRecuperationClients", _external=True)).json()]
    form.IdIntervenant.choices = [
        (str(i[0]), str(i[1])+' '+str(i[2]))
        for i in requests.get(url_for("api.ApiRecuperationListeIntervenants", _external=True)).json()
    ]
    
    deleteform = DeleteProjetForm()
    deleteform.IdProjet.choices = [(str(projet[0]), projet[1]) for projet in ListeProjet]

    Modifierform = ModifierForm()
    Modifierform.IdClient.choices = form.IdClient.choices
    Modifierform.IdIntervenant.choices = form.IdIntervenant.choices

    return render_template('Projet.html', ListeProjet=ListeProjet, form=form, deleteform=deleteform, modifyform=Modifierform)


@projet.route('/projet/nouveau', methods=['POST'])
@login_required
def CreationDeProjet():
    form = ProjetForm()
    form.IdClient.choices = [(str(client[0]), client[1]) for client in requests.get(url_for("api.ApiRecuperationClients", _external=True)).json()]
    form.IdIntervenant.choices = [
        (str(i[0]), str(i[1])+' '+str(i[2]))
        for i in requests.get(url_for("api.ApiRecuperationListeIntervenants", _external=True)).json()
    ]
    print(form.IdIntervenant.choices)
    if form.validate_on_submit():
        if form.IdIntervenant.data:
            donnees = { 'nom': form.nomP.data, 
                        'status' : int(form.Status.data), 
                        'start_date': form.start_date.data.strftime('%Y-%m-%d'), 
                        'client_id': int(form.IdClient.data),
                        'intervenants': form.IdIntervenant.data
                        }
            

            requests.post(url_for("api.ApiCreationProjet", _external=True), json = donnees)
            flash('Projet créé !', 'success')
        else:
            donnees = { 'nom': form.nomP.data, 
                        'status' : int(form.Status.data), 
                        'start_date': form.start_date.data.strftime('%Y-%m-%d'), 
                        'client_id': int(form.IdClient.data),
                        'intervenants': None
                        }
            

            requests.post(url_for("api.ApiCreationProjet", _external=True), json = donnees)
            flash('Projet créé !', 'success')
    else:
        flash('Erreur lors de la création du projet', 'error')
        
    return redirect(url_for('projet.ListeProjets'))

class DeleteProjetForm(FlaskForm):
    IdProjet = SelectField("Projet à supprimer", choices=[], validators=[DataRequired()])
    submit = SubmitField("Supprimer le projet")

@projet.route('/projet/supprimer', methods=['POST'])
@login_required
def SuppressionProjet():
    form = DeleteProjetForm()
    form.IdProjet.choices = [(str(projet[0]), projet[1]) for projet in requests.get(url_for("api.ApiRecuperationInfoProjet", _external=True)).json()]
    
    if form.validate_on_submit():
        IdProjetPy = int(form.IdProjet.data)
        requests.delete(url_for("api.ApiSuppressionProjet", IdProjet=IdProjetPy, _external=True))
        flash('Projet supprimé !', 'success')
    else:
        flash('Erreur lors de la suppression du projet', 'error')
        
    return redirect(url_for('projet.ListeProjets'))


class ModifierForm(FlaskForm):
    nomP = StringField("Nom du projet", validators=[DataRequired()])
    Status = SelectField("Donner le statut du projet", choices = [ ('0',"En cours"),  ('1',"Terminé")] ,validators=[DataRequired()])
    start_date = DateField('Date de début', format='%Y-%m-%d', validators=[DataRequired()])
    IdClient = SelectField("Client", validators=[DataRequired()])
    IdIntervenant = SelectMultipleField(
        "Intervenant", 
        validators=[at_least_one], 
        widget=ListWidget(prefix_label=False), 
        option_widget=CheckboxInput()
    )
    submit = SubmitField("Modifier le projet")

#Classe qui correspond au formulaire de creation de projet
@projet.route('/projet/modifier/<int:IdProjet>', methods=['GET', 'POST'])
@login_required
def ModificationProjet(IdProjet):
    # On récupère un format LISTE pour éviter les dictionnaires:
    # [IdProjet, NomProjet, Status, DateDeCreation, IdClient, [IdIntervenant...]]
    InfoProjet = requests.get(url_for("api.ApiRecuperationInfoProjetDetails", IdProjet=IdProjet, _external=True)).json()
    
    Modifierform = ModifierForm()
    Modifierform.IdClient.choices = [(str(client[0]), client[1]) for client in requests.get(url_for("api.ApiRecuperationClients", _external=True)).json()]
    Modifierform.IdIntervenant.choices = [
        (str(i[0]), str(i[1])+' '+str(i[2]))
        for i in requests.get(url_for("api.ApiRecuperationListeIntervenants", _external=True)).json()
    ]
    
    if Modifierform.validate_on_submit():
        donnees = { 'nom': Modifierform.nomP.data, 
                    'status' : int(Modifierform.Status.data), 
                    'start_date': Modifierform.start_date.data.strftime('%Y-%m-%d'), 
                    'client_id': int(Modifierform.IdClient.data),
                    'intervenants': Modifierform.IdIntervenant.data
                  }
        requests.put(url_for("api.ApiModificationProjet", IdProjet=IdProjet, _external=True), json = donnees)
        flash('Projet modifié !', 'success')
        return redirect(url_for('projet.ListeProjets'))

    if isinstance(InfoProjet, list) and len(InfoProjet) >= 6:
        Modifierform.nomP.data = InfoProjet[1]
        Modifierform.Status.data = str(InfoProjet[2])
        try:
            Modifierform.start_date.data = datetime.strptime(InfoProjet[3], '%Y-%m-%d').date()
        except Exception:
            Modifierform.start_date.data = None
        Modifierform.IdClient.data = str(InfoProjet[4])
        Modifierform.IdIntervenant.data = [str(i) for i in (InfoProjet[5] or [])]

    ListeProjet = requests.get(url_for("api.ApiRecuperationInfoProjet", _external=True)).json()
    form = ProjetForm()
    form.IdClient.choices = [(str(client[0]), client[1]) for client in requests.get(url_for("api.ApiRecuperationClients", _external=True)).json()]
    form.IdIntervenant.choices = [
        (str(i[0]), str(i[1])+' '+str(i[2]))
        for i in requests.get(url_for("api.ApiRecuperationListeIntervenants", _external=True)).json()
    ]

    deleteform = DeleteProjetForm()
    deleteform.IdProjet.choices = [(str(projet[0]), projet[1]) for projet in ListeProjet]
    
    return render_template(
        'Projet.html',
        ListeProjet=ListeProjet,
        form=form,
        deleteform=deleteform,
        modifyform=Modifierform,
        PopUpCible='ModificationProjet',
        IdProjet=IdProjet,
    )
