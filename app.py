<<<<<<< HEAD
from flask import Flask, g
from dotenv import dotenv_values
=======
from click import echo
from flask import Flask
from dotenv import dotenv_values, load_dotenv
>>>>>>> Matching
from flask_bcrypt import Bcrypt
import os

# Load environment variables from .env file
load_dotenv()  # charge .env depuis la racine du workspace

config = dotenv_values('.env')
app = Flask(__name__, template_folder='blueprints/templates')

app.url_map.strict_slashes = False
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.secret_key = config.get('SECRET_TOKEN')
bcrypt = Bcrypt(app)

# Debug: Print the secret key
print("DEBUG: SECRET_KEY =", os.getenv("SECRET_TOKEN"))

from blueprints.home import home
from blueprints.authentification import authentification
from blueprints.client import client
from blueprints.roles import roles
from blueprints.db import db
from blueprints.api import api
from blueprints.intervenant import intervenant
from blueprints.mission import mission
from blueprints.projet import projet
<<<<<<< HEAD
from blueprints.profil import profil
from blueprints.Kanban import kanban
=======
from blueprints.matching import matching
>>>>>>> Matching

authentification.bcrypt = bcrypt

app.register_blueprint(home)
app.register_blueprint(authentification)
app.register_blueprint(client)
app.register_blueprint(roles)
app.register_blueprint(db)
app.register_blueprint(api)
app.register_blueprint(intervenant)
app.register_blueprint(mission)
app.register_blueprint(projet)
<<<<<<< HEAD
app.register_blueprint(profil)
app.register_blueprint(kanban)


#config flask-login
from flask_login import LoginManager

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'authentification.login'
login_manager.login_message = "Connexion requise pour accéder à cette page"

from blueprints.authentification import init_login_manager
init_login_manager(login_manager)



@app.teardown_appcontext
def close_connection(exception): 
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

=======
app.register_blueprint(matching)
>>>>>>> Matching

if __name__ == '__main__':
    app.run(debug=True)

