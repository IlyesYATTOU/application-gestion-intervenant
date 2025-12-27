from flask import Blueprint, render_template, url_for, redirect, request, flash, session
from blueprints.db import get_db
import sqlite3


authentification = Blueprint('authentification', __name__, template_folder='templates')

bcrypt = None   #bcrypt initialisé dans app.py


# app.secret_key = 'A_CONFIGURER'    #ou générer avec: secrets.token_hex()



"""flask-login"""
from flask_login import UserMixin, login_user, logout_user, current_user, login_required

#classe pour utilisateur (pour utiliser les methodes, current_user...)
class User(UserMixin):
    def __init__(self, id, nom, prenom, email):
        self.id = id 
        self.email = email
        self.nom = nom
        self.prenom = prenom

def init_login_manager(login_manager):
    @login_manager.user_loader
    def load_user(id):
        db = get_db()
        db.row_factory = sqlite3.Row
        cur=db.cursor()
        res = cur.execute('SELECT * FROM Utilisateur WHERE IdUtilisateur = ?', (id,))
        user = res.fetchone()  
        if user:
            return User(user['IdUtilisateur'],user['NomUtilisateur'],user['PrenomUtilisateur'],user['EmailUtilisateur'])
        return None


"""routes"""

@authentification.route('/login', methods=['GET','POST'])

def login():
    if request.method == 'POST':
        donnee = request.form
        mail = donnee.get('mail')
        password = donnee.get('psw')

        db = get_db()
        db.row_factory = sqlite3.Row  #permet d'accéder aux attributs par son nom

        cur=db.cursor()
        res = cur.execute('SELECT * FROM Utilisateur WHERE EmailUtilisateur = ?', (mail,))
        user = res.fetchone()

        if user: #si utilisateur existe
            if authentification.bcrypt.check_password_hash(user['MdpUtilisateur'], password):
                logged_user=User(user['IdUtilisateur'],user['NomUtilisateur'],user['PrenomUtilisateur'],user['EmailUtilisateur'])
                login_user(logged_user) #commence session
                flash('Connexion réussie', 'success')

                # next_page = request.args.get('next')    #pour renvoyer vers la page initiale voulue
                # return redirect(next_page or url_for('home.accueil'))
                return redirect(url_for('home.accueil'))

            else:
                flash('Mot de passe incorrect', 'error')
                return render_template('login.html')
            return render_template('login.html')
        else:
            flash('mail incorrect', 'error')
            return render_template('login.html')


    return render_template('login.html')


@authentification.route('/register', methods=['GET','POST'])

def register():
    if request.method == 'POST':
        nom = request.form['nom']
        prenom = request.form['prenom']
        mail = request.form['mail']
        mdp = request.form['psw']
        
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
        db.execute('INSERT INTO Utilisateur (NomUtilisateur, PrenomUtilisateur, EmailUtilisateur, MdpUtilisateur) VALUES (?, ?, ?, ?)', (nom, prenom, mail, mdp_hash))
        db.commit()
        flash('Compte créé hehe', 'success')
        return redirect(url_for('authentification.login'))

    return render_template('register.html')


@authentification.route('/logout')

def logout():
    logout_user()
    session.pop('_flashes', None)  # Efface les anciens messages flash
    flash("Déconnexion réussie", 'success')
    return redirect(url_for('home.accueil'))




