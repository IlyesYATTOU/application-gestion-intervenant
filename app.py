<<<<<<< HEAD
<<<<<<< HEAD
from flask import Flask
from dotenv import dotenv_values
from blueprints.home import home
from blueprints.authentification import authentification
from blueprints.client import client
from blueprints.roles import roles
from blueprints.db import db
from blueprints.api import api
from blueprints.intervenant import intervenant
from blueprints.mission import mission
from blueprints.projet import projet

config = dotenv_values('.env')
app = Flask(__name__, template_folder='blueprints/templates')

app.url_map.strict_slashes = False
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.secret_key = config.get('SECRET_TOKEN')

app.register_blueprint(home)
app.register_blueprint(authentification)
app.register_blueprint(client)
app.register_blueprint(roles)
app.register_blueprint(db)
app.register_blueprint(api)
app.register_blueprint(intervenant)
app.register_blueprint(mission)
app.register_blueprint(projet)

if __name__ == '__main__':
    app.run(debug=True)
=======
from flask import Flask, render_template
from Flask_bcrypt import Bcrypt
=======
from flask import Flask, render_template, url_for, redirect, request
from flask_bcrypt import Bcrypt

# import sqlite3
# database ='database.db'
>>>>>>> 26d1724 (fichier register et login, début mdp chiffré)

app = Flask(__name__)
# bcrypt = Bcrypt(app)

# def get_db(): 
#     db = getattr(g, '_database', None)
#     if db is None:
#         db = g._database = sqlite3.connect(database)
#     return db


# @app.teardown_appcontext
# def close_connection(exception): 
#     db = getattr(g, '_database', None)
#     if db is not None:
#         db.close()


##blabla sql



@app.route('/')
def accueil():
    return render_template('accueil.html')



@app.route('/login', methods=['GET','POST'])
def login():
    # if request.method == 'POST':
        # donnees = request.form
        # if True:
        #     return render_template('login.html', username=nom)
        # else:
        #     return render_template('login.html')

    return render_template('login.html')


@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        # nom = request.form['username']
        # mdp = request.form['psw']
        
        #vérif si username existe déjà .........

        # chiffrement du mot de passe
        # mdp_hash = bcrypt.generate_password_hash(mdp).decode('utf-8')
        
        #enregistrement dans la bdd...
        
        return redirect('/login')
    return render_template('register.html')




if __name__ == '__main__':
    app.run(debug=True)
>>>>>>> c23943b (création de dossier/fichier et modif de login.html)
