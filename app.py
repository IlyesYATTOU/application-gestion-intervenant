from dotenv import dotenv_values

from flask import Flask

from blueprints.home import home

config = dotenv_values('.env')

app = Flask(__name__, template_folder='blueprints/templates')

app.url_map.strict_slashes = False

app.config['TEMPLATES_AUTO_RELOAD'] = True

app.secret_key = config.get('SECRET_TOKEN')

app.register_blueprint(home)

