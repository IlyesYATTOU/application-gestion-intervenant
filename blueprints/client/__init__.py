from flask import Blueprint, render_template, jsonify, request
import pandas as pd 
from blueprints.api import ApiUpload

client = Blueprint('client', __name__, template_folder='templates')

@client.route('/file_upload', methods=['GET', 'POST'])
def file_upload():
    file = request.files.get("file")

    if not file:
        return render_template('upload.html')
    else: 
        message = ApiUpload(file)
        message = message[0].get_json()
        return render_template('upload.html', message = message)