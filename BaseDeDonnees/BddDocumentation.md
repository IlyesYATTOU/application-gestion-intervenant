# Base de Données : Gestion de Projets et Intervenants

## a) Tables principales

### Client
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdClient | INTEGER | PK, AUTOINCREMENT | Identifiant unique du client |
| NomClient | TEXT | UNIQUE, NOT NULL | Nom du client |
| EmailClient | TEXT | | Email du client |
| SecteurClient | TEXT | NOT NULL | Secteur d’activité |
| DateDeCreation | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| DerniereModification | DATETIME | DEFAULT CURRENT_TIMESTAMP | Dernière modification |

```
NomClient => Chaine de caractere contenant le nom du client  
EmailClient => Chaine de caractere contenant l'email du client
SecteurClient => Chaine de caractere contenant le secteur d'activité du client
DateDeCreation => Date et heure de creation de l'enregistrement
DerniereModification => Date et heure de la derniere modification de l'enregistrement
```


### Utilisateur
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdUtilisateur | INTEGER | PK, AUTOINCREMENT | Identifiant unique |
| NomUtilisateur | TEXT | NOT NULL | Nom |
| PrenomUtilisateur | TEXT | NOT NULL | Prénom |
| EmailUtilisateur | TEXT | UNIQUE, NOT NULL | Email |
| MdpUtilisateur | TEXT | NOT NULL | Mot de passe |
| Role | TEXT | | Rôle de l’utilisateur |
| Permission | INTEGER | | Niveau de permission |
| IdAlt | TEXT | UNIQUE | Identifiant alternatif |
| DateDeCreation | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| DerniereModification | DATETIME | DEFAULT CURRENT_TIMESTAMP | Dernière modification |

```
NomUtilisateur => Chaine de caractere contenant le nom de l'utilisateur
PrenomUtilisateur => Chaine de caractere contenant le prenom de l'utilisateur
EmailUtilisateur => Chaine de caractere contenant l'email de l'utilisateur (unique)
MdpUtilisateur => Chaine de caractere contenant le mot de passe de l'utilisateur
Role => Chaine de caractere contenant le role de l'utilisateur
Permission => Entier representant le niveau de permission de l'utilisateur
IdAlt => Chaine de caractere contenant un identifiant alternatif pour l'utilisateur (unique)
DateDeCreation => Date et heure de creation de l'enregistrement
DerniereModification => Date et heure de la derniere modification de l'enregistrement
```

### Projet
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdProjet | INTEGER | PK, AUTOINCREMENT | Identifiant unique |
| NomProjet | TEXT | UNIQUE, NOT NULL | Nom du projet |
| Status | BOOLEAN | DEFAULT 1 | Statut actif ou inactif |
| IdClient | INTEGER | FK → Client(IdClient) | Client associé |
| DateDeCreation | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| DerniereModification | DATETIME | DEFAULT CURRENT_TIMESTAMP | Dernière modification |

```
NomProjet => Chaine de caractere contenant le nom du projet (unique)
Status => Booleen indiquant si le projet est termine (1) ou en cours (0)
IdClient => Entier faisant reference a l'identifiant du client associe au projet
DateDeCreation => Date et heure de creation de l'enregistrement
DerniereModification => Date et heure de la derniere modification de l'enregistrement
```

### Mission
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdMission | INTEGER | PK, AUTOINCREMENT | Identifiant unique |
| TitreMission | TEXT | NOT NULL | Titre de la mission |
| DescriptionMission | TEXT | NOT NULL | Description détaillée |
| ChargeHoraire | INTEGER | DEFAULT 0 | Charge horaire prévue |
| Deadline | DATE | DEFAULT '3000-12-31' | Date limite sous le format YYYY-MM-DD (IMPERATIF) |
| IdClient | INTEGER | FK → Client(IdClient) | Client concerné |
| DriveMission | TEXT | | Lien vers fichiers |
| DateDeCreation | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| DerniereModification | DATETIME | DEFAULT CURRENT_TIMESTAMP | Dernière modification |

```
TitreMission => Chaine de caractere contenant le titre de la mission
DescriptionMission => Chaine de caractere contenant la description detaillee de la mission afin de permettre un meilleur matching
ChargeHoraire => Entier representant la charge horaire prevue pour la mission
Deadline => Date representant la date limite pour la realisation de la mission
IdClient => Entier faisant reference a l'identifiant du client concerne par la mission
DriveMission => Chaine de caractere contenant le lien vers les fichiers relatifs a la mission
DateDeCreation => Date et heure de creation de l'enregistrement
DerniereModification => Date et heure de la derniere modification de l'enregistrement
```

### Intervenant
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdIntervenant | INTEGER | PK, AUTOINCREMENT | Identifiant unique |
| NomIntervenant | TEXT | NOT NULL | Nom |
| PrenomIntervenant | TEXT | | Prénom |
| EmailIntervenant | TEXT | UNIQUE, NOT NULL | Email |
| TempsAConsacrer | INTEGER | DEFAULT 0 | Disponibilité totale |
| LienDrive | TEXT | | Lien vers documents |
| DateDeCreation | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| DerniereModification | DATETIME | DEFAULT CURRENT_TIMESTAMP | Dernière modification |

```
NomIntervenant => Chaine de caractere contenant le nom de l'intervenant
PrenomIntervenant => Chaine de caractere contenant le prenom de l'intervenant
EmailIntervenant => Chaine de caractere contenant l'email de l'intervenant (unique)
TempsAConsacrer => Entier representant le temps total que l'intervenant peut consacrer aux missions
LienDrive => Chaine de caractere contenant le lien vers les documents relatifs a l'intervenant
DateDeCreation => Date et heure de creation de l'enregistrement
DerniereModification => Date et heure de la derniere modification de l'enregistrement
```

## b) Tables de liaison

### Competences
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdCompetence | INTEGER | PK, AUTOINCREMENT | Identifiant unique |
| Nom | TEXT | UNIQUE, NOT NULL | Nom de la compétence |
| DateDeCreation | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| DerniereModification | DATETIME | DEFAULT CURRENT_TIMESTAMP | Dernière modification |

```
Nom => Chaine de caractere contenant le nom de la competence (unique)
DateDeCreation => Date et heure de creation de l'enregistrement
DerniereModification => Date et heure de la derniere modification de l'enregistrement
```


### CompetencesIntervenant (M:N)
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdIntervenant | INTEGER | FK → Intervenant | Intervenant |
| IdCompetence | INTEGER | FK → Competences | Compétence |
| Note | INTEGER | DEFAULT 0 | Note / 10 |
| DateDeCreation | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| DerniereModification | DATETIME | DEFAULT CURRENT_TIMESTAMP | Dernière modification |
**PK = (IdIntervenant, IdCompetence)**

```
IdIntervenant => Entier faisant reference a l'identifiant de l'intervenant
IdCompetence => Entier faisant reference a l'identifiant de la competence
Note => Entier representant la note de l'intervenant pour cette competence (sur 10)
DateDeCreation => Date et heure de creation de l'enregistrement
DerniereModification => Date et heure de la derniere modification de l'enregistrement
```

### CompetencesRequises (Mission)
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdMission | INTEGER | FK → Mission | Mission |
| IdCompetence | INTEGER | FK → Competences | Compétence requise |
| Note | INTEGER | DEFAULT 0 | Importance de la compétence (sur 10)|
| DateDeCreation | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| DerniereModification | DATETIME | DEFAULT CURRENT_TIMESTAMP | Dernière modification |
**PK = (IdMission, IdCompetence)**

```
IdMission => Entier faisant reference a l'identifiant de la mission
IdCompetence => Entier faisant reference a l'identifiant de la competence requise pour la mission
Note => Entier representant l'importance de la competence pour la mission (sur 10)
DateDeCreation => Date et heure de creation de l'enregistrement
DerniereModification => Date et heure de la derniere modification de l'enregistrement
```

### Intervention (M:N)
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdIntervention | INTEGER | PK, AUTOINCREMENT | Identifiant unique |
| IdProjet | INTEGER | FK → Projet | Projet associé |
| IdIntervenant | INTEGER | FK → Intervenant | Intervenant affecté |
| Role | TEXT | | Rôle dans le projet |
| DateDeCreation | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| DerniereModification | DATETIME | DEFAULT CURRENT_TIMESTAMP | Dernière modification |

```
IdProjet => Entier faisant reference a l'identifiant du projet
IdIntervenant => Entier faisant reference a l'identifiant de l'intervenant affecte au projet
Role => Chaine de caractere contenant le role de l'intervenant dans le projet
DateDeCreation => Date et heure de creation de l'enregistrement
DerniereModification => Date et heure de la derniere modification de l'enregistrement
```

### DisponibiliteIntervenant
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdDisponibilite | INTEGER | PK, AUTOINCREMENT | Identifiant unique |
| IdIntervenant | INTEGER | FK → Intervenant | Intervenant concerné |
| DateDebut | DATE | NOT NULL | Début de disponibilité |
| DateFin | DATE | NOT NULL | Fin de disponibilité |
| DateDeCreation | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| DerniereModification | DATETIME | DEFAULT CURRENT_TIMESTAMP | Dernière modification |

```
IdIntervenant => Entier faisant reference a l'identifiant de l'intervenant concerne
DateDebut => Date representant le debut de la periode de disponibilite de l'intervenant
DateFin => Date representant la fin de la periode de disponibilite de l'intervenant
DateDeCreation => Date et heure de creation de l'enregistrement
DerniereModification => Date et heure de la derniere modification de l'enregistrement
```

### ContactClient
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdContact | INTEGER | PK, AUTOINCREMENT | Identifiant unique |
| IdClient | INTEGER | FK → Client | Client concerné |
| DateContact | DATETIME | NOT NULL | Date du contact |
| ContenuContact | TEXT | NOT NULL | Description du contact |
| DateDeCreation | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| DerniereModification | DATETIME | DEFAULT CURRENT_TIMESTAMP | Dernière modification |

```
IdClient => Entier faisant reference a l'identifiant du client concerne
DateContact => Date et heure du contact avec le client
ContenuContact => Chaine de caractere contenant la description du contact avec le client
DateDeCreation => Date et heure de creation de l'enregistrement
DerniereModification => Date et heure de la derniere modification de l'enregistrement
```

### Interactions
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdInteraction | INTEGER | PK, AUTOINCREMENT | Identifiant unique |
| IdClient | INTEGER | FK → Client | Client concerné |
| DateInteraction | DATETIME | | Date de l’interaction |
| TypeInteraction | TEXT | | Type d’interaction |
| Description | TEXT | | Détails |
| DateDeCreation | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| DerniereModification | DATETIME | DEFAULT CURRENT_TIMESTAMP | Dernière modification |

```
IdClient => Entier faisant reference a l'identifiant du client concerne
DateInteraction => Date et heure de l'interaction avec le client
TypeInteraction => Chaine de caractere contenant le type d'interaction avec le client (ex: appel, reunion, email, etc.)
Description => Chaine de caractere contenant les details de l'interaction avec le client
DateDeCreation => Date et heure de creation de l'enregistrement
DerniereModification => Date et heure de la derniere modification de l'enregistrement
```

### Kanban
| Champ | Type | Contraintes | Description |
|-------|------|-------------|------------|
| IdJalons | INTEGER | PK, AUTOINCREMENT | Identifiant unique |
| NomJalons | TEXT | | Nom du jalon |
| StatusJalons | REAL | | Avancement entre 0 et 1 |
| DatePrevue | DATE | | Date prévue |
| IdProjet | INTEGER | FK → Projet | Projet associé |

```
StatusJalons => 0 : a faire, 1 : termine, entre les deux : en cours
```
