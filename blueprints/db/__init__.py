import os
import sqlite3
from flask import current_app, g


def get_db():
    """Renvoie la connexion SQLite de la requête, fermée dans app.py à la fin de celle-ci."""
    dbase = getattr(g, '_database', None)
    if dbase is None:
        chemin = os.path.join(current_app.instance_path, 'BDD_PP2I.db')
        dbase = g._database = sqlite3.connect(chemin)
        dbase.execute('PRAGMA foreign_keys = ON')
    return dbase
