from flask import Blueprint, render_template

client = Blueprint('client', __name__, template_folder='templates')

@client.route('/file_upload',methods=['POST','GET'])
def file_upload():
    return render_template('upload.html')