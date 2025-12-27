# Documentation de l'application TNS Projet Manager

## 1. Introduction

L'application **TNS Projet Manager** permet la gestion des projets de l'association TNS. Elle facilite le suivi des projets, l'avancement des tâches, la gestion des intervenants, et offre plusieurs fonctionnalités pour organiser et coordonner efficacement les projets.

Les principales fonctionnalités offertes par l'application sont :  

- Création de nouveaux projets  
- Suivi de l'avancement des projets  
- Gestion des intervenants  
- Modification et suppression de projets existants  

---

## 2. Page d'accueil

La page d'accueil présente un aperçu général de l'application et des projets en cours. Elle sert de point de départ pour accéder aux différentes fonctionnalités de gestion des projets. *(À compléter selon le contenu exact de votre page d'accueil)*

---

## 3. Gestion des projets

La page **Projets** est organisée en deux espaces distincts :  

- **À gauche :** un tableau qui répertorie tous les projets avec leurs informations détaillées, notamment :  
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




## 5. Notes supplémentaires

- Tous les formulaires disposent de validations pour s'assurer que les champs obligatoires sont remplis.  
- L'avancement d'un projet est calculé automatiquement et affiché en pourcentage. 
- L'avancement se calcule par rapport au kanban (en comptant le nombre de jalons realise) 

