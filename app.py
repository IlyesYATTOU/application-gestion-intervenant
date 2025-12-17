from flask import Flask, render_template, url_for, redirect, request, g, flash, session
from flask_bcrypt import Bcrypt

from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required


import sqlite3
database ='static/database/BDD_PP2I.db'

app = Flask(__name__)
app.secret_key = 'A_CONFIGURER'    #ou générer avec: secrets.token_hex()
bcrypt = Bcrypt(app)


#pour connection bdd
def get_db(): 
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(database)
        db.row_factory = sqlite3.Row  #permet d'avoir des lignes qui sont comme des tuples (avec indice) et un dico (avec nom colonne)
    return db


@app.teardown_appcontext
def close_connection(exception): 
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()



"""flask-login"""

#settup de base
login_manager = LoginManager()  #pour connecter le compte
login_manager.init_app(app)

login_manager.login_view = 'login' #affiche la page login si pas de @login_required
login_manager.login_message = "Connexion requise pour accéder à cette page" #message automatique si pas connecté sur une page locked

#classe pour utilisateur (pour utiliser les methodes)
class User(UserMixin):
    def __init__(self, id, nom, prenom, email, mdp):
        self.id = id 
        self.email = email
        self.nom = nom
        self.prenom = prenom
        self.password = mdp

@login_manager.user_loader
def load_user(id):
    db = get_db()
    cur=db.cursor()
    res = cur.execute('SELECT * FROM Utilisateur WHERE IdUtilisateur = ?', (id,))
    user = res.fetchone()  
    if user:
        return User(user['IdUtilisateur'],user['NomUtilisateur'],user['PrenomUtilisateur'],user['EmailUtilisateur'],user['MdpUtilisateur'])
    return None


"""routes"""

@app.route('/')
def accueil():
    return render_template('accueil.html')


@app.route('/login', methods=['GET','POST'])

def login():
    if request.method == 'POST':
        donnee = request.form
        mail = donnee.get('mail')
        password = donnee.get('psw')

        db = get_db()
        cur=db.cursor()
        res = cur.execute('SELECT * FROM Utilisateur WHERE EmailUtilisateur = ?', (mail,))
        user = res.fetchone()

        if user: #si utilisateur existe
            if bcrypt.check_password_hash(user['MdpUtilisateur'], password):
                logged_user=User(user['IdUtilisateur'],user['NomUtilisateur'],user['PrenomUtilisateur'],user['EmailUtilisateur'],user['MdpUtilisateur'])
                login_user(logged_user) #commence session

                # next_page = request.args.get('next')    #pour renvoyer vers la page initiale voulue
                # return redirect(next_page or url_for('accueil'))
                return redirect(url_for('accueil'))

            else:
                flash('Mot de passe incorrect', 'error')
                return render_template('login.html')
            return render_template('login.html')
        else:
            flash('ID incorrect', 'error')
            return render_template('login.html')


    return render_template('login.html')


@app.route('/register', methods=['GET','POST'])

def register():
    if request.method == 'POST':
        nom = request.form['nom']
        prenom = request.form['prenom']
        mail = request.form['mail']
        mdp = request.form['psw']
        
        db = get_db()
        
        #Vérif si mail existe déjà (est déjà utilisé)
        cur=db.cursor()
        res = cur.execute('SELECT * FROM Utilisateur WHERE EmailUtilisateur = ?', (mail,))
        if res.fetchone() is not None:
            flash("Ce mail est déjà lié à un compte", 'error')
            return render_template('register.html')

        mdp_hash = bcrypt.generate_password_hash(mdp).decode('utf-8')  
        
        #Ajoute le compte dans la bdd
        db.execute('INSERT INTO Utilisateur (NomUtilisateur, PrenomUtilisateur, EmailUtilisateur, MdpUtilisateur) VALUES (?, ?, ?, ?)', (nom, prenom, mail, mdp_hash))
        db.commit()
        flash('Compte créé hehe', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/logout')

def logout():
    logout_user() 
    flash("Déconnexion réussie", 'success')
    return redirect(url_for('accueil'))


@app.route('/profil')
@login_required # à mettre pour truc restreint
def profil():
    return render_template('profil.html', email=current_user.email)




if __name__ == '__main__':
    app.run(debug=True)
