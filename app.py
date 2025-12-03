from flask import Flask, render_template, url_for, redirect, request, g
from flask_bcrypt import Bcrypt


import sqlite3
database ='BDD_PP2I.db'

app = Flask(__name__)
bcrypt = Bcrypt(app)

def get_db(): 
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(database)
    return db


@app.teardown_appcontext
def close_connection(exception): 
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()



@app.route('/')
def accueil():
    return render_template('accueil.html')



@app.route('/login', methods=['GET','POST'])

def login():
    if request.method == 'POST':
        username = request.form['uname']
        password = request.form['psw']

        db = get_db()
        cur=db.cursor()

        res = db.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = res.fetchone()

        if user: #si utilisateur existe
            if bcrypt.check_password_hash(user['password'], password):
                flash("Connexion réussie", 'success')
                return redirect(url_for('accueil'))
            else:
                flash('Mot de passe incorrect', 'error')
        else:
            flash('Compte inconnu', 'error')

    return render_template('login.html')


@app.route('/register', methods=['GET','POST'])

def register():
    if request.method == 'POST':
        nom = request.form['username']
        mdp = request.form['psw']
        
        db = get_db()
        
        #Vérif si username existe déjà
        cur=db.cursor()
        res = cur.execute('SELECT id FROM users WHERE username = ?', (nom,))
        if res.fetchone() is not None:
            flash("Ce nom d'utilisateur est déjà pris.", 'error')
            return render_template('register.html')

        mdp_hash = bcrypt.generate_password_hash(mdp).decode('utf-8')
        
        #Ajoute le compte dans la bdd
        db.execute('INSERT INTO users (username, password) VALUES (?, ?)', (nom, mdp_hash))
        db.commit()
        flash('Compte créé hehe', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

if __name__ == '__main__':
    app.run(debug=True)
