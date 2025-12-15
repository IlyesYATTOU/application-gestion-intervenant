from flask import Blueprint, render_template, url_for

authentification = Blueprint('authentification', __name__, template_folder='templates')

from blueprints.db import get_db
from flask import request, render_template, redirect, url_for, flash, session
from app import bcrypt

@authentification.route('/login', methods=['GET','POST'])

def login():
    if request.method == 'POST':
        donnee = request.form
        username = donnee.get('uname')
        password = donnee.get('psw')

        db = get_db()
        cur=db.cursor()
        res = cur.execute('SELECT * FROM Utilisateur WHERE EmailUtilisateur = ?', (username,))
        user = res.fetchone()

        if user: #si utilisateur existe
            if bcrypt.check_password_hash(user['MdpUtilisateur'], password):
                session['uname'] = username
                return redirect(url_for('accueil'))
            else:
                flash('Mot de passe incorrect', 'error')
                return render_template('login.html')
        return render_template('login.html')

    return render_template('login.html')


@authentification.route('/register', methods=['GET','POST'])

def register():
    if request.method == 'POST':
        nom = request.form['username']
        mdp = request.form['psw']
        
        db = get_db()
        
        #Vérif si username existe déjà
        cur=db.cursor()
        res = cur.execute('SELECT * FROM Utilisateur WHERE EmailUtilisateur = ?', (nom,))
        if res.fetchone() is not None:
            flash("Ce nom d'utilisateur est déjà pris.", 'error')
            return render_template('register.html')

        mdp_hash = bcrypt.generate_password_hash(mdp).decode('utf-8')  
        
        #Ajoute le compte dans la bdd
        db.execute('INSERT INTO Utilisateur (EmailUtilisateur, MdpUtilisateur) VALUES (?, ?)', (nom, mdp_hash))
        db.commit()
        flash('Compte créé hehe', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@authentification.route('/logout')
def logout():
    session.pop('uname', None)
    flash("Déconnexion réussie", 'success')
    return redirect(url_for('login'))