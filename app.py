from flask import Flask, render_template, url_for, redirect, request, g, flash
from flask_bcrypt import Bcrypt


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



#routes

@app.route('/')
def accueil():
    return render_template('accueil.html')


@app.route('/login', methods=['GET','POST'])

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
                flash("Connexion réussie", 'success')
                ##rajouter session ici!!
                return render_template('login.html')

            else:
                flash('Mot de passe incorrect', 'error')
                return render_template('login.html')  #ou ?? redirect(request.url)  -->page de la requête (voir diff)
        else:
            flash('Compte inconnu', 'error')
            return render_template('login.html')
    
    else:
        return render_template('login.html')




@app.route('/register', methods=['GET','POST'])

def register():
    if request.method == 'POST':
        donnee=request.form
        nom = donnee.get('username')
        mdp = donnee.get('psw')
        
        db = get_db()
        
        #Vérif si username existe déjà
        cur=db.cursor()
        res = cur.execute('SELECT * FROM Utilisateur WHERE EmailUtilisateur = ?', (nom,))
        if res.fetchone():
            flash("Ce nom d'utilisateur est déjà pris.", 'error')
            return render_template('register.html')

        mdp_hash = bcrypt.generate_password_hash(mdp).decode('utf-8')  
        
        #Ajoute le compte dans la bdd
        db.execute('INSERT INTO Utilisateur (EmailUtilisateur, MdpUtilisateur) VALUES (?, ?)', (nom, mdp_hash))
        db.commit()
        flash('Compte créé hehe', 'success')
        return redirect(url_for('login'))

    else:
        return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('uname', None)  #supprime clé uname
    return redirect(url_for('login'))




if __name__ == '__main__':
    app.run(debug=True)
