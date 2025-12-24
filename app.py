from flask import Flask, g
from dotenv import dotenv_values
from flask_bcrypt import Bcrypt

config = dotenv_values('.env')
app = Flask(__name__, template_folder='blueprints/templates')

app.url_map.strict_slashes = False
app.config['TEMPLATES_AUTO_RELOAD'] = True

app.secret_key = 'A_CONFIGURER'    #ou générer avec: secrets.token_hex()
bcrypt = Bcrypt(app)


#blueprints
from blueprints.home import home
from blueprints.authentification import authentification
from blueprints.profil import profil

authentification.bcrypt = bcrypt

app.register_blueprint(home)
app.register_blueprint(authentification)
app.register_blueprint(profil)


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


if __name__ == '__main__':
    app.run(debug=True)
