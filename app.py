from flask import Flask, render_template, url_for, redirect, request
from flask_bcrypt import Bcrypt

# import sqlite3
# database ='database.db'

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
