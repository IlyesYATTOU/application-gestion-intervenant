from flask import Blueprint, render_template,send_file, redirect, url_for, request
from datetime import datetime
from blueprints.api import ApiUpload, ApiExport
import os

client = Blueprint('client', __name__, template_folder='templates')

@client.route('/file_upload', methods=['GET', 'POST'])
def file_upload(message=""):
    file = request.files.get("file")

    if not file:
        return render_template('upload.html', message = message)
    else: 
        message = ApiUpload(file)
        message = message[0].get_json()
        return render_template('upload.html', message = message)

@client.route('/file_import', methods=['GET'])  
def file_import():
    ApiExport()
    message = ApiExport()[0].get_json()
    date = datetime.today().strftime('%Y-%m-%d')
    return send_file('client.csv', as_attachment=True, download_name=f"Clients_{date}.csv", mimetype='text/csv')