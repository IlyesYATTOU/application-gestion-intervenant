from flask import Blueprint, render_template, url_for, redirect, request, flash, session
from blueprints.db import get_db
import sqlite3
import uuid

authentification = Blueprint('authentification', __name__, template_folder='templates')

bcrypt = None   #bcrypt initialisé dans app.py


# app.secret_key = 'A_CONFIGURER'    #ou générer avec: secrets.token_hex()



"""flask-login"""
from flask_login import UserMixin, login_user, logout_user, current_user, login_required

#classe pour utilisateur (pour utiliser les methodes, current_user...)
class User(UserMixin):
    def __init__(self, id, nom, prenom, email, alternative_id):
        self.id = id 
        self.email = email
        self.nom = nom
        self.prenom = prenom
        self.alternative_id = alternative_id  #id alternatif (autre que id pour les cookies "remember me")
    def get_id(self):
        return str(self.alternative_id)


def init_login_manager(login_manager):
    @login_manager.user_loader
    def load_user(idalt):
        db = get_db()
        db.row_factory = sqlite3.Row
        cur=db.cursor()
        res = cur.execute('SELECT * FROM Utilisateur WHERE IdAlt = ?', (idalt,))
        user = res.fetchone()  
        cur.close()
        if user:
            return User(user['IdUtilisateur'], user['NomUtilisateur'], user['PrenomUtilisateur'], user['EmailUtilisateur'], user['IdAlt'])
        return None


"""routes"""

@authentification.route('/login', methods=['GET','POST'])

def login():
    if request.method == 'POST':
        donnee = request.form
        mail = donnee.get('mail')
        password = donnee.get('psw')
        remember = True if donnee.get('remember') else False

        db = get_db()
        db.row_factory = sqlite3.Row  #permet d'accéder aux attributs par son nom

        cur=db.cursor()
        res = cur.execute('SELECT * FROM Utilisateur WHERE EmailUtilisateur = ?', (mail,))
        user = res.fetchone()
        cur.close()
        if user: #si utilisateur existe
            if authentification.bcrypt.check_password_hash(user['MdpUtilisateur'], password):
                logged_user=User(user['IdUtilisateur'],user['NomUtilisateur'],user['PrenomUtilisateur'],user['EmailUtilisateur'], user['IdAlt'])
                login_user(logged_user, remember=remember) #commence session
                if not remember:
                    session.permanent = False
                flash('Connexion réussie', 'success')

                next_page = request.args.get('next')    #pour renvoyer vers la page initiale voulue
                return redirect(next_page or url_for('home.accueil'))

            else:
                flash('Mot de passe incorrect', 'error')
                return render_template('login.html')
            return render_template('login.html')
        else:
            flash('Mail incorrect', 'error')
            return render_template('login.html')
    return render_template('login.html')

def verif_mdp(mdp_hash, mdp):
    return authentification.bcrypt.check_password_hash(mdp_hash, mdp)

def hash_mdp(mdp):
    return authentification.bcrypt.generate_password_hash(mdp).decode('utf-8')
    
@authentification.route('/register', methods=['GET','POST'])

def register():
    if request.method == 'POST':
        nom = request.form['nom']
        prenom = request.form['prenom']
        mail = request.form['mail']
        mdp = request.form['psw']
        id_alt = str(uuid.uuid4()) #génère id unique

        db = get_db()
        db.row_factory = sqlite3.Row  
        
        #Vérif si mail existe déjà (est déjà utilisé)
        cur=db.cursor()
        res = cur.execute('SELECT * FROM Utilisateur WHERE EmailUtilisateur = ?', (mail,))
        if res.fetchone() is not None:
            flash("Ce mail est déjà lié à un compte", 'error')
            return render_template('register.html')

        mdp_hash = authentification.bcrypt.generate_password_hash(mdp).decode('utf-8')  
        
        #Ajoute le compte dans la bdd
        db.execute('INSERT INTO Utilisateur (NomUtilisateur, PrenomUtilisateur, EmailUtilisateur, MdpUtilisateur, IdAlt) VALUES (?, ?, ?, ?, ?)', (nom, prenom, mail, mdp_hash, id_alt))
        db.commit()
        cur.close()
        flash('Compte créé hehe', 'success')
        return redirect(url_for('authentification.login'))

    return render_template('register.html')


@authentification.route('/logout')

def logout():
    logout_user()
    session.pop('_flashes', None)  #efface les anciens messages flash
    flash("Déconnexion réussie", 'success')
    return redirect(url_for('authentification.login'))




