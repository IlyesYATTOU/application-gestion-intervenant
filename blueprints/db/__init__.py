import os
import sqlite3
from flask import g, Blueprint, current_app

db = Blueprint('db', __name__, template_folder='templates')

DATABASE = os.path.join('instance', 'BDD_PP2I.db')
def get_db():
    dbase = getattr(g, '_database', None)
    if dbase is None:
        dbase = g._database = sqlite3.connect(DATABASE)
        dbase.execute('PRAGMA foreign_keys = ON')
    return dbase