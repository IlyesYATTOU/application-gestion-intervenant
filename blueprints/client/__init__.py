from flask import Blueprint 
from flask import Flask, render_template, request, redirect, url_for, session, flash
import requests
from blueprints.db import get_db

client = Blueprint('client', __name__, template_folder='templates')


@client.route('/GestionClients', methods=['GET'])
def GestionClients():
    return render_template('GestionClients.html')