# Projet SCEP

## Présentation

Bienvenue sur le projet de la SCEP. Veuillez suivre le tutoriel suivant pour utiliser notre application

---

## Prérequis

* Python 3 installé sur votre machine
* `pip` disponible

---

## Installation et configuration

### Cloner le projet

Assurez-vous d’avoir récupéré le dépôt du projet sur votre machine.

### Créer le fichier `.env`

À la racine du projet, créez un fichier nommé `.env` et ajoutez-y la variable suivante :

```
SECRET_TOKEN='A_CONFIGURER'
```

### Créer et activer un environnement virtuel

Effectuez les commandes suivantes pour obtenir l'environnement de l'application
```bash
python3 -m venv venv
source venv/bin/activate
```

### Installer les dépendances

Installez les modules avec :

```bash
pip install -r requirement.txt
```

---

## Lancement de l’application

Placez vous a la racine du projet puis executez 
```bash
EXPORT FLASK_APP=app.py 
flask run
```

Une fois demarre:

* Ouvrez votre navigateur a l'adresse fournie par FLASK dans la console *(ctrl+click gauche)* et accédez à l'application
* Connectez-vous pour pouvoir accéder aux fonctionnalités de l’application

---

## Utilisation

Après connexion, vous pourrez utiliser l’ensemble des fonctionnalités proposées par l’application SCEP.

---

## Remarques

* Assurez-vous que l’environnement virtuel est bien activé avant de lancer l’application.
* Vérifiez que le fichier `.env` est correctement configuré.
* La base de donnees est presente dans un dossier instance a la racine du projet qui n'est pas public (pour securiser les donnees). Cependant, toutes les informations (shema, tables, relations) sont documentees dans le dossier BaseDeDonnees.




### Sources : 


https://hackersandslackers.com/your-first-flask-application/ => Pour apprendre un grands nombre de generalite sur notre application (en particulier pour les formulaires)


https://youtu.be/uiV5PpBuZLI?si=lVu_InDFL-J6CHgT => Pour faire des modales sans utiliser js 

https://developer.mozilla.org/fr/docs/Learn_web_development/Core/Styling_basics/Handling_conflicts => Utile pour comprendre le fait qu'il y a des priorites en css et que !important peut les outrepasser mais c'est vraiment pas conseille 

https://codepen.io/imprakash/pen/GgNMXO => Apprendre a faire des popup sans js donc permet de faire une interface avec plusieurs boutons

https://www.w3schools.com/cssref/atrule_keyframes.php => Pour apprendre a faire des transitions comme sur after effect (concept de keyframe configurable)

https://www.youtube.com/watch?v=wNxzTCanVZQ&t=589s => Pour faire un message flash quand un ajout est reussi 

https://www.datacamp.com/fr/tutorial/coalesce-sql-function => Decouverte de la fonction COALESCE de sql qui permet d'eviter d'avoir des valeurs vides
https://www.datacamp.com/doc/mysql/mysql-group-concat=> Decouverte de group Concat afin de ne pas avoir de doublons et concatener sur une meme ligne des informations (Parfait quaqnd on utilise des tables pivot qui creent ce genre de relation a doublons)

https://www.youtube.com/watch?v=FcaT3WmQAdI => permet d'apprendre a faire des forms reactif quand on a besoin d'ajouter plusieurs competences pour une mission 


https://developer.mozilla.org/fr/docs/Web/CSS/Reference/Properties/flex-direction => apprendre a faire des flex en collone ou ligne (pratique pour display les choix ici)

https://www.youtube.com/watch?v=d0jR-2UB9Y0 => Faire des checkbox pour ajouter plusieurs intervenant par exemple

https://www.youtube.com/watch?v=XYCwCQwH0Ig => J'ai appris beaucoup sur java script sur ceette video et la facon dont je pouvais placer tout mes requettes api du coter client (les triples requete me derangeait en passant par le serveur)

https://etienner.github.io/application-crud-en-javascript/ => pareil que la ligne d'avant, tres bien pour savoir faire un crud simple 

https://docs.djangoproject.com/fr/6.0/ref/csrf/ => J'essaye d'apprendre comment securiser notre sites et api

https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Event_bubbling => permet de comprendre comment faire des choses avec les parents de nos target

Pour tester la classe TestApiRecuperationClients (par exemple) :
python -m pytest ./blueprints/api/test_init.py::TestApiRecuperationClients -v

https://youtu.be/EgpLj86ZHFQ?si=C0AfAJCq-yZ31-sY => m'a permis de comprendre comment simuler une base de données pour les pytest

https://www.w3resource.com/sqlite/sqlite-triggers.php => trigger sql pour faire automatiquement des taches