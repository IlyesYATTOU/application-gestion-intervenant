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

app = Flask(__name__)


@app.route('/login')
def login():
    return render_template('login.html')


if __name__ == '__main__':
    app.run(debug=True)
>>>>>>> c23943b (création de dossier/fichier et modif de login.html)
