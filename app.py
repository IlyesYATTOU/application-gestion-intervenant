from flask import Flask, render_template, request, redirect, url_for
from flask_bcrypt import Bcrypt


app = Flask(__name__)

#accueil
@app.route('/')
def home():
    return render_template('home.html')




#pour lancer le serveur
if __name__ == '__main__':
    app.run(debug=True)


