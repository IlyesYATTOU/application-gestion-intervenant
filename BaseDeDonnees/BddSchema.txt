CREATE TABLE Client (
    IdClient INTEGER PRIMARY KEY AUTOINCREMENT,
    NomClient TEXT UNIQUE NOT NULL,
    EmailClient TEXT,
    SecteurClient TEXT NOT NULL,
    "DateDeCreation" DATETIME DEFAULT CURRENT_TIMESTAMP,
    DerniereModification DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Utilisateur (
    IdUtilisateur INTEGER PRIMARY KEY AUTOINCREMENT,
    NomUtilisateur TEXT NOT NULL,
    PrenomUtilisateur TEXT NOT NULL,
    EmailUtilisateur TEXT UNIQUE NOT NULL,
    MdpUtilisateur TEXT NOT NULL,
    Role TEXT,
    Permission INTEGER,
    IdAlt TEXT UNIQUE,
    "DateDeCreation" DATETIME DEFAULT CURRENT_TIMESTAMP,
    DerniereModification DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE Competences (
    IdCompetence INTEGER PRIMARY KEY AUTOINCREMENT,
    Nom TEXT UNIQUE NOT NULL,
    "DateDeCreation" DATETIME DEFAULT CURRENT_TIMESTAMP,
    DerniereModification DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE "Intervenant" (
    IdIntervenant INTEGER PRIMARY KEY AUTOINCREMENT,
    NomIntervenant TEXT NOT NULL,
    PrenomIntervenant TEXT,
    EmailIntervenant TEXT UNIQUE NOT NULL,
    TempsAConsacrer INTEGER NOT NULL DEFAULT 0,
    LienDrive TEXT,
    "DateDeCreation" DATETIME DEFAULT CURRENT_TIMESTAMP,
    DerniereModification DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE "Projet" (
    IdProjet INTEGER PRIMARY KEY AUTOINCREMENT,
    NomProjet TEXT UNIQUE NOT NULL,
    Status BOOLEAN DEFAULT 1,
    IdClient INTEGER NOT NULL,
    "DateDeCreation" DATETIME DEFAULT CURRENT_TIMESTAMP,
    DerniereModification DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (IdClient) REFERENCES Client(IdClient) ON DELETE CASCADE
);
CREATE TABLE Mission (
    IdMission INTEGER PRIMARY KEY AUTOINCREMENT,
    TitreMission TEXT NOT NULL,
    DescriptionMission TEXT,
    ChargeHoraire INTEGER DEFAULT 0,
    Deadline DATE DEFAULT '3000-12-31',
    IdClient INTEGER NOT NULL,
    DriveMission TEXT,
    "DateDeCreation" DATETIME DEFAULT CURRENT_TIMESTAMP,
    DerniereModification DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (IdClient) REFERENCES Client(IdClient) ON DELETE CASCADE
);

CREATE TABLE CompetencesIntervenant (
    IdIntervenant INTEGER NOT NULL,
    IdCompetence INTEGER NOT NULL,
    Note INTEGER DEFAULT 0,
    "DateDeCreation" DATETIME DEFAULT CURRENT_TIMESTAMP,
    DerniereModification DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (IdIntervenant, IdCompetence),
    FOREIGN KEY (IdIntervenant) REFERENCES "Intervenant"(IdIntervenant) ON DELETE CASCADE,
    FOREIGN KEY (IdCompetence) REFERENCES Competences(IdCompetence)
);

CREATE TABLE CompetencesRequises (
    IdMission INTEGER NOT NULL,
    IdCompetence INTEGER NOT NULL,
    Note INTEGER DEFAULT 0,
    "DateDeCreation" DATETIME DEFAULT CURRENT_TIMESTAMP,
    DerniereModification DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (IdMission, IdCompetence),
    FOREIGN KEY (IdMission) REFERENCES Mission(IdMission) ON DELETE CASCADE,
    FOREIGN KEY (IdCompetence) REFERENCES Competences(IdCompetence)
);
CREATE TABLE Intervention (
    IdIntervention INTEGER PRIMARY KEY AUTOINCREMENT,
    IdProjet INTEGER NOT NULL,
    IdIntervenant INTEGER NOT NULL,
    Role TEXT,
    "DateDeCreation" DATETIME DEFAULT CURRENT_TIMESTAMP,
    DerniereModification DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (IdProjet) REFERENCES Projet(IdProjet) ON DELETE CASCADE,
    FOREIGN KEY (IdIntervenant) REFERENCES "Intervenant"(IdIntervenant) ON DELETE CASCADE
);
CREATE TABLE DisponibiliteIntervenant (
    IdDisponibilite INTEGER PRIMARY KEY AUTOINCREMENT,
    IdIntervenant INTEGER NOT NULL,
    DateDebut DATE NOT NULL,
    DateFin DATE NOT NULL,
    "DateDeCreation" DATETIME DEFAULT CURRENT_TIMESTAMP,
    DerniereModification DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (IdIntervenant) REFERENCES "Intervenant"(IdIntervenant) ON DELETE CASCADE
);
CREATE TABLE "ContactClient" (
    IdContact INTEGER PRIMARY KEY AUTOINCREMENT,
    IdClient INTEGER NOT NULL,
    DateContact DATETIME NOT NULL,
    ContenuContact TEXT NOT NULL,
    "DateDeCreation" DATETIME DEFAULT CURRENT_TIMESTAMP,
    DerniereModification DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (IdClient) REFERENCES Client(IdClient)
);
CREATE TABLE "Interactions" (
    IdInteraction INTEGER PRIMARY KEY AUTOINCREMENT,
    IdClient INTEGER NOT NULL,
    DateInteraction DATETIME,
    TypeInteraction TEXT,
    Description TEXT,
    "DateDeCreation" DATETIME DEFAULT CURRENT_TIMESTAMP,
    DerniereModification DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (IdClient) REFERENCES Client(IdClient) ON DELETE CASCADE
);
CREATE TABLE Kanban (
                IdJalons INTEGER PRIMARY KEY AUTOINCREMENT,
                NomJalons TEXT,
                StatusJalons REAL,
                DatePrevue DATE,
                IdProjet INTEGER,
                FOREIGN KEY(IdProjet) REFERENCES Projet(IdProjet) ON DELETE CASCADE
            );