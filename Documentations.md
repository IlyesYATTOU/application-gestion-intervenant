# Documentation de l'application TNS Projet Manager

## 1. Introduction

L'application **TNS Projet Manager** permet la gestion des projets de l'association TNS. Elle permet de suivre des projets, l'avancement des tâches, la gestion des intervenants, et facilite l'organisation et la coordination des projets.


## 2. Page d'accueil

La page d'accueil présente un aperçu général de l'application et des projets en cours. Elle sert de point de départ pour accéder aux différentes fonctionnalités de gestion des projets.

---

## 3. Gestion des projets

La page **Projets** est organisée en deux espaces distincts :  

- **À gauche :** un tableau qui répertorie tous les projets et les informations qui leurs sont associees : 
  - Id du projet  
  - Nom du projet  
  - Statut (en cours ou terminé)  
  - Date de création  
  - Client associé  
  - Pourcentage d'avancement  
  - Liste des intervenants  

- **À droite :** un panneau de boutons permettant de gérer les projets, avec les actions suivantes :

### a) Ajouter un projet

En cliquant sur **"Ajouter un projet"**, un **pop-up** s'ouvre.  
Vous pouvez alors remplir toutes les informations nécessaires pour créer un projet dans la base de données :  

- Nom du projet  
- Statut  
- Date de début  
- Client associé  
- Intervenants  

Après validation, le projet est ajouté à la base de données et apparaît immédiatement dans le tableau.

### b) Supprimer un projet

Pour supprimer un projet, cliquez sur **"Supprimer un projet"**.  
Un pop-up s'ouvre, vous permettant de sélectionner le projet à supprimer dans une liste déroulante.  
Le projet choisi sera alors retiré de la base de données et du tableau.

### c) Modifier un projet

Pour modifier un projet, cliquez sur **"Modifier un projet"** (ou le bouton correspondant).  
Le processus se déroule en deux étapes :  

1. Sélectionnez le projet à modifier dans la liste déroulante du pop-up.  
2. Les informations actuelles du projet s'affichent dans le formulaire. Vous pouvez alors modifier :  
   - Le nom du projet  
   - Le statut  
   - La date de début  
   - Le client associé  
   - Les intervenants  

Après validation, les modifications sont sauvegardées dans la base de données et le tableau est mis à jour.

### d) Aspect technique 

- Utilisation de **Flask** pour la partie serveur et les routes.  
- Utilisation de **Flask-WTF** et **WTForms** pour la gestion des formulaires.  
- Les **pop-ups** sont gérés via **JavaScript** pour ouvrir et fermer les formulaires sans recharger la page.  
- Les données sont récupérées et envoyées via des appels **API REST** (GET, POST, PUT, DELETE).  

---

### 4. Matching

La page de **Matching** est uniquement composee d'un bouton et d'un champ de selection qui permet de choisir une mission. 

Lorsque vous pressez le bouton, le matching debute et vous arrivez alors sur la page qui donne le resultat de celui ci. 

--- 

# 1. Organisation du resultat 

## Système de matching par points

Le matching des intervenants avec une mission repose sur un **système de points**.  
Plus un intervenant (ou un groupe d’intervenants) obtient de points, plus il est considéré comme pertinent pour la mission concernée.

### Principe général

Le calcul des points s’effectue pour une mission donnée (par exemple : **Mission X**) en fonction des compétences requises et de plusieurs critères de sélection.

### Calcul des points par compétence

- Chaque mission définit une **note minimale requise** pour chaque compétence.
- Pour une compétence donnée (par exemple : **Compétence Y**), si la note minimale requise est **7/10** :
  - Un intervenant gagne **1 point pour chaque point au-dessus de la note minimale**.
  - Exemple :
    - L’intervenant **Z** possède la compétence **Y** avec une note de **9/10**.
    - Il obtient donc **2 points** pour cette compétence (9 − 7 = 2).

### Conditions de disqualification

Un intervenant ou un groupe d’intervenants est **automatiquement disqualifié** dans les cas suivants :

- Il ne couvre **pas l’ensemble des compétences requises** pour la mission.
- Le temps qu’il peut allouer au projet est **insuffisant pour respecter la deadline**.

### Gestion des groupes d’intervenants

- Les groupes d’intervenants sont autorisés.
- Un **malus est appliqué aux groupes**, afin de favoriser les équipes plus petites et plus efficaces.
- Plus le groupe est grand, plus le malus est important.


---

## 5. Gestion des clients

La page **Clients** est organisée en deux espaces distincts :  

- **À gauche :** un tableau qui répertorie tous les clients et les informations qui leurs sont associées : 
  - IdClient du client  
  - NomClient du client    
  - EmailClient du client  
  - SecteurClient du client
  - Derniere Modification  

- **À droite :** un panneau de boutons permettant de gérer les clients, avec les actions suivantes :

### a) Ajouter un client

En cliquant sur **"Ajouter Client"**, une **pop-up** s'ouvre.  
Vous pouvez alors remplir toutes les informations nécessaires pour créer un client dans la base de données :  

- Nom du client 
- Email à contacter 
- Secteur d'activité 

Après validation, le client est ajouté à la base de données et apparaît immédiatement dans le tableau.

### b) Supprimer un client

Pour supprimer un client, cliquez sur **"Supprimer Client"**.  
Un pop-up s'ouvre, vous permettant de sélectionner le client à supprimer dans une liste déroulante.  
Le client choisi sera alors retiré de la base de données et du tableau.

### c) Modifier un client

Pour modifier un client, cliquez sur **"Modifier Client"** (ou le bouton correspondant).  
Le processus se déroule en deux étapes :  

1. Sélectionnez le client à modifier dans la liste déroulante du pop-up.  
2. Les informations actuelles du projet s'affichent dans le formulaire. Vous pouvez alors modifier :  
  - Nom du client 
  - Email à contacter 
  - Secteur d'activité
Après validation, les modifications sont sauvegardées dans la base de données et le tableau est mis à jour.

### d) Aller à l'historique des clients

Pour accéder à l'historique des interactions avec un client, cliquez sur **"Aller à l'historique des clients"**.
Le processus se déroule en deux étapes :

1. Sélectionnez le client dont vous souhaitez consulter l'historique de ses interactions
2. S'ouvre alors une nouvelle page contenant un tableau qui liste :
  - Description du message
  - Type d'interaction
  - Date d'envoi du message
  - Dernière modification

et les actions suivantes accessibles par des boutons :
  - Ajouter une interaction
  - Supprimer une interaction
  - Modifier une interaction
  - Retour à la page des clients
  - Retour à la page d'accueil

#### i) Ajouter une interaction

En cliquant sur **"Ajouter une interaction"**, une **pop-up** s'ouvre.  
Vous pouvez alors remplir toutes les informations nécessaires pour créer une interaction dans la base de données :  

  - Type d'interaction 
  - Date d'envoi du message
  - Description du message 

Après validation, l'interaction est ajoutée à la base de données et apparaît immédiatement dans le tableau.

#### ii) Supprimer une interaction

Pour supprimer une interaction, cliquez sur **"Supprimer une interaction"**.
Un pop-up s'ouvre, vous permettant de sélectionner l'interaction à supprimer dans une liste déroulante.
L'interaction choisie sera alors retirée de la base de données et du tableau.

#### iii) Modifier une interaction
Pour modifier une interaction, cliquez sur la ligne correspondante dans le tableau.
S'affichent alors les informations actuelles de l'interaction dans un formulaire. Vous pouvez alors modifier :
  - Type d'interaction 
  - Date d'envoi du message
  - Description du message
Après validation, les modifications sont sauvegardées dans la base de données et le tableau est mis à jour.

### e) Upload

En cliquant sur le bouton **"Parcourir...Aucun fichier sélectionné."**, trouvez le dossier que vous souhaitez upload puis validez avec le bouton **"Upload File"**.

### f) Download

En cliquant sur le bouton **"Download"**, téléchargez la table de clients.

### g) Aspect technique 

- Utilisation de **Flask** pour la partie serveur et les routes.  
- Utilisation de **Flask-WTF** et **WTForms** pour la gestion des formulaires.  
- Les **pop-ups** sont gérés via **JavaScript** pour ouvrir et fermer les formulaires sans recharger la page.  
- Les données sont récupérées et envoyées via des appels **API REST** (GET, POST, PUT, DELETE).  

---

## 6. Gestion des intervenants

La page présente un tableau qui répertorie tous les intervenants et les informations qui leurs sont associées : 
  - Nom de l'intervenant  
  - Email de l'intervenant 
  - Temps à consacrer (heures/semaine) 
  - Lien Drive
  - Compétences de l'intervenant 

Sous le tableau, un bouton permet d'ajouter un intervenant :

### a) Ajouter un intervenant

En cliquant sur **"Ajouter un intervenant"**, une **pop-up** s'ouvre.  
Vous pouvez alors remplir toutes les informations nécessaires pour créer un intervenant dans la base de données :
- Nom de l'intervenant  
- Email de l'intervenant 
- Temps à consacrer (heures/semaine) 
- Période de disponibilité (date de début et date de fin)
- Lien Drive
- Compétences de l'intervenant

Si l'intervenant possède plusieurs compétences, vous pouvez les ajouter une par une en utilisant le bouton **"Ajouter une compétence"**.

Si la compétence n'existe pas encore dans la base de données, vous pouvez la créer en cliquant sur le bouton **"Ajouter une nouvelle compétence"**.

Après validation, l'intervenant est ajouté à la base de données et apparaît immédiatement dans le tableau.

### b) Accéder à la page personnelle d'un intervenant

Pour accéder à la page personnelle d'un intervenant, cliquez sur la ligne correspondante dans le tableau.
S'ouvre alors une page personnelle contenant les informations de l'intervenant, un tableau listant ses compétences et un tableau pour ses disponibilités.

Sur la page personnelle, plusieurs actions sont possibles via des boutons :
- Ajouter une compétence
- Supprimer une compétence
- Modifier une compétence
- Ajouter une disponibilité
- Supprimer une disponibilité
- Modifier une disponibilité
- Modifier les informations de l'intervenant

#### i) Ajouter une compétence
En cliquant sur **"Ajouter"** dans la table des compétences, une **pop-up** s'ouvre.  
Vous pouvez alors remplir toutes les informations nécessaires pour ajouter une compétence à l'intervenant dans la base de données :
- Sélectionner une compétence existante dans une liste déroulante
- Ou créer une nouvelle compétence en cliquant sur le bouton **"Ajouter une nouvelle compétence"** 
- Attribuer une note à la compétence (sur 10)
Après validation, la compétence est ajoutée à la base de données et apparaît immédiatement dans le tableau des compétences de l'intervenant.

#### ii) Supprimer une compétence
Pour supprimer une compétence, cliquez sur **"X"**.
Une **pop-up** s'affiche pour confirmer la suppression ou non. Si oui, la compétence choisie sera alors retirée de la base de données et du tableau des compétences de l'intervenant.

#### iii) Modifier une compétence
Pour modifier une compétence, cliquez sur le bouton **"Modifier"**.
Les informations actuelles de la compétence s'affichent dans un formulaire. Vous pouvez alors modifier :
- La note attribuée à la compétence (sur 10)
Après validation, les modifications sont sauvegardées dans la base de données et le tableau est mis à jour.

#### iv) Ajouter une disponibilité
En cliquant sur **"Ajouter"**, une **pop-up** s'ouvre.
Vous pouvez alors remplir toutes les informations nécessaires pour ajouter une disponibilité à l'intervenant dans la base de données :
- Date de début
- Date de fin
Après validation, la disponibilité est ajoutée à la base de données et apparaît immédiatement dans le tableau des disponibilités de l'intervenant.

#### v) Supprimer une disponibilité
Pour supprimer une disponibilité, cliquez sur **"X"**.
Après validation via une **pop-up**, la disponibilité choisie sera alors retirée de la base de données et du tableau des disponibilités de l'intervenant.

#### vi) Modifier une disponibilité
Pour modifier une disponibilité, cliquez sur le bouton **"Modifier"**.
Les informations actuelles de la disponibilité s'affichent dans un formulaire. Vous pouvez alors modifier :
- La date de début
- La date de fin
Après validation, les modifications sont sauvegardées dans la base de données et le tableau est mis à jour.

#### vii) Modifier les informations de l'intervenant
Pour modifier les informations de l'intervenant, cliquez sur le bouton **"Modifier le profil"**.
Les informations actuelles de l'intervenant s'affichent dans un formulaire. Vous pouvez alors modifier :
- Nom de l'intervenant
- Prenom de l'intervenant  
- Email de l'intervenant 
- Temps à consacrer (heures/semaine)
- Période de disponibilité (date de début et date de fin)
- Lien Drive
- Compétences de l'intervenant
Après validation, les modifications sont sauvegardées dans la base de données et la page est mise à jour.

---

## 7. Gestion du profil

Lors de la connexion à l'application, l'utilisateur doit cliquer sur le bouton **"Connexion"** pour se connecter.

Sur la page de connexion, l'utilisateur doit entrer son email et son mot de passe ou créer un nouveau compte s'il n'en possède pas encore.

Après une connexion réussie, l'utilisateur est redirigé vers la page d'accueil de l'application et **"Profil"**apparaît en haut à droite de la page, et **"Connexion"** est remplacé par **"Déconnexion"**.

En cliquant sur **"Déconnexion"**, l'utilisateur est déconnecté de l'application et redirigé vers la page de connexion.

En cliquant sur **"Profil"**, l'utilisateur accède à sa page personnelle où il peut voir et modifier :
- Son nom d'utilisateur
- Son prénom
- Son adresse e-mail
- Son mot de passe

--- 

## 217. Notes supplémentaires

- Tous les formulaires disposent de validations pour s'assurer que les champs obligatoires sont remplis.  
- L'avancement d'un projet est calculé automatiquement et affiché en pourcentage. 
- L'avancement se calcule par rapport au kanban (en comptant le nombre de jalons realise) 
- Si l'utilisateur essaye d'accéder à une page protégée sans être connecté, il sera renvoyé à la page login.
