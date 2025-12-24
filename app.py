from click import echo
from flask import Flask
from dotenv import dotenv_values, load_dotenv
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
from blueprints.matching import matching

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
app.register_blueprint(matching)

if __name__ == '__main__':
    app.run(debug=True)

