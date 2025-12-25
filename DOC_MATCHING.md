# Documentation du Module de Matching - Problématiques et Solutions

Ce document récapitule les défis techniques rencontrés lors du développement de l'algorithme de matching et les solutions implémentées.

## 1. Gestion de l'Intégrité des Données (Erreurs de Type)
### Problème
Des erreurs `TypeError: '>=' not supported between instances of 'NoneType' and 'float'` survenaient car certaines colonnes de la base de données (`TempsAConsacrer`, `ChargeHoraire`, `Note`) contenaient des valeurs `NULL`.
### Solution
- **Hardening BDD** : Migration des tables pour ajouter des contraintes `NOT NULL` avec des valeurs par défaut (`0`).
- **Code Défensif** : Utilisation systématique de `.get(cle, 0)` pour les dictionnaires et de `COALESCE` ou vérifications `if x is not None` lors de la récupération des données.

## 2. Logique de l'Algorithme de Groupe
### Problème
L'algorithme devait pouvoir proposer non seulement des individus seuls, mais aussi des équipes (combinaisons de 1 à 5 personnes) capables de couvrir la charge horaire d'une mission.
### Défis rencontrés
- **Efficacité Décroissante** : Plus un groupe est grand, moins il est efficace (perte de temps en communication). Solution : Intégration d'un `CoeeficientEfficacite` (1.0 à 0.6).
- **Scoring de Groupe** : Comment noter une équipe ? Solution : Pour chaque compétence requise, on retient la **note maximale** présente au sein du groupe (`max(notes_du_groupe)`).

## 3. Filtrage des Résultats (Le défi des "Supersets")
### Problème Initial
Un intervenant était "bloqué" dès sa première apparition dans un match, empêchant de voir d'autres combinaisons valides.
### Problème Secondaire
En autorisant tout, on se retrouvait avec des résultats redondants. Si le duo `{Jean, Alice}` suffit pour la mission, proposer le trio `{Jean, Alice, Expert}` n'a aucun intérêt car l'Expert est "en trop".
### Solution Implémentée : Filtrage par Sous-Ensembles
L'algorithme trie d'abord tous les groupes par score. Ensuite, il ne garde un groupe que si **aucun de ses sous-ensembles** n'a déjà été retenu avec un meilleur score.
- **Résultat** : On voit toutes les alternatives minimales (ex: `Jean+Alice` OU `Jean+Expert`), mais on cache les groupes inutilement larges.

## 4. Erreurs de Parcours (Debug)
- **IndexError** : Corrigé en ajoutant une vérification `if not InfoMission` (cas où une mission n'a aucune compétence requise).
- **ValueError (Unpacking)** : Corrigé en retournant un `render_template` au lieu d'un tuple brut que Flask interprétait mal.
- **Scope** : Correction de la portée des variables (déplacement de `Selectionne = []` hors des boucles de combinaisons).

## 5. Évolutions Futures Possibles
- **Scoring Pondéré** : Donner plus d'importance à certaines compétences critiques.
- **Optimisation Performance** : Pour de très grandes bases d'intervenants, limiter les `combinations` aux profils ayant au moins une compétence en commun avec la mission.
