from flask import Blueprint, render_template, url_for

home = Blueprint('client', __name__, template_folder='templates')
