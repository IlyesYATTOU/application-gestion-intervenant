import os
import sqlite3
from flask import g, Blueprint, current_app
from db import db_path

db = Blueprint('db', __name__, template_folder='templates')

DATABASE = db_path()

def get_db():
    dbase = getattr(g, '_database', None)
    if dbase is None:
        dbase = g._database = sqlite3.connect(DATABASE)
    return dbase

@db.teardown_appcontext
def close_connection(exception): 
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()
