import os
import secrets
from datetime import timedelta

from dotenv import load_dotenv
from flask import Flask, g
from flask_bcrypt import Bcrypt
from flask_login import LoginManager

from blueprints.api import api
from blueprints.api.client import ClientApi
from blueprints.api.ia import ia
from blueprints.api.mission import MissionApi
from blueprints.authentification import authentification, init_login_manager
from blueprints.client import client
from blueprints.home import home
from blueprints.intervenant import intervenant
from blueprints.Kanban import kanban
from blueprints.matching import matching
from blueprints.mission import mission
from blueprints.profil import profil
from blueprints.projet import projet

load_dotenv()  # charge .env depuis la racine du projet

app = Flask(__name__, template_folder='blueprints/templates', instance_relative_config=True)

app.url_map.strict_slashes = False
app.config['TEMPLATES_AUTO_RELOAD'] = True

# Sans SECRET_TOKEN, une clé temporaire est générée : les sessions sont perdues au redémarrage
app.secret_key = os.getenv('SECRET_TOKEN') or secrets.token_hex(32)
bcrypt = Bcrypt(app)
app.config['SESSION_PERMANENT'] = False
app.config['REMEMBER_COOKIE_DURATION'] = timedelta(days=30)

authentification.bcrypt = bcrypt

app.register_blueprint(home)
app.register_blueprint(authentification)
app.register_blueprint(client)
app.register_blueprint(api)
app.register_blueprint(intervenant)
app.register_blueprint(mission)
app.register_blueprint(projet)
app.register_blueprint(profil)
app.register_blueprint(kanban)
app.register_blueprint(matching)
app.register_blueprint(ClientApi)
app.register_blueprint(MissionApi)
app.register_blueprint(ia)

# Configuration de flask-login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'authentification.login'
login_manager.login_message = "Connexion requise pour accéder à cette page"
login_manager.login_message_category = "error"

init_login_manager(login_manager)


@app.teardown_appcontext
def close_connection(exception): 
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

if __name__ == '__main__':
    app.run(debug=True)
