# Specification interface web HomeHub

## 1. Objectif

L'interface web HomeHub est un portail prive pour la famille.

Apres connexion, l'utilisateur arrive sur une page d'accueil qui permet de choisir :

- `Fichiers`
- `Cameras`
- plus tard : Wake on LAN, supervision, domotique, autres modules

L'interface doit etre securisee :

- compte utilisateur obligatoire ;
- mot de passe ;
- OTP obligatoire ;
- pas d'inscription publique ;
- roles ;
- permissions par utilisateur.

## 2. Types d'utilisateurs

### User normal

Un utilisateur normal peut :

- acceder a son propre espace fichier ;
- creer des dossiers dans son espace ;
- deposer des fichiers dans son espace ;
- telecharger ses fichiers ;
- renommer ses fichiers et dossiers ;
- supprimer ses fichiers et dossiers ;
- acceder aux cameras uniquement si la permission est activee pour lui.

Un utilisateur normal ne peut pas :

- voir les fichiers d'un autre utilisateur ;
- acceder a l'administration ;
- modifier les roles ;
- modifier les permissions cameras ;
- voir les logs globaux.

### Admin

Un admin peut :

- acceder a son propre espace fichier ;
- gerer les utilisateurs ;
- creer ou desactiver des comptes ;
- changer les roles ;
- activer ou desactiver l'acces camera d'un utilisateur ;
- acceder aux pages d'administration futures ;
- eventuellement acceder aux espaces utilisateurs si cette option est ajoutee explicitement plus tard.

Decision initiale recommandee :

- meme un admin n'accede pas automatiquement aux fichiers personnels des autres depuis l'interface normale.
- si une fonction "admin fichiers" est ajoutee plus tard, elle doit etre separee et journalisee.

## 3. Permissions

Chaque utilisateur a :

- un `role` : `user` ou `admin`
- une permission `can_access_cameras` : `true` ou `false`
- un espace fichier personnel

Exemple :

```text
romain
  role: admin
  can_access_cameras: true
  files_root: /srv/homehub/storage/family-files/romain

parent-1
  role: user
  can_access_cameras: true
  files_root: /srv/homehub/storage/family-files/parent-1

parent-2
  role: user
  can_access_cameras: false
  files_root: /srv/homehub/storage/family-files/parent-2
```

## 4. Connexion

Flux de connexion :

```text
Page login
  -> identifiant + mot de passe
  -> si valide : demande OTP
  -> OTP valide
  -> creation session
  -> page accueil
```

Regles :

- OTP obligatoire pour tous les comptes.
- session expiree automatiquement apres une duree definie.
- blocage temporaire apres trop d'echecs.
- logs locaux des connexions et echecs.

## 5. Page accueil

Apres connexion, l'utilisateur voit des tuiles ou boutons :

- `Fichiers`
- `Cameras` si `can_access_cameras = true`
- `Administration` si `role = admin`

La page ne doit pas afficher les modules interdits.

## 6. Page fichiers

Chaque utilisateur a son propre espace racine.

Exemple :

```text
/srv/homehub/storage/family-files/romain/
/srv/homehub/storage/family-files/membre-1/
/srv/homehub/storage/family-files/membre-2/
```

Operations autorisees :

- lister le contenu d'un dossier ;
- creer un dossier ;
- deposer un fichier ;
- telecharger un fichier ;
- renommer un fichier ;
- renommer un dossier ;
- supprimer un fichier ;
- supprimer un dossier.

Regles critiques :

- aucun chemin ne doit pouvoir sortir du dossier de l'utilisateur.
- interdire les chemins contenant `../`.
- resoudre le chemin final et verifier qu'il reste dans la racine utilisateur.
- limiter la taille des uploads.
- journaliser suppression, renommage et upload.
- ne jamais executer les fichiers.

## 7. Page cameras

La page cameras est visible uniquement si :

```text
user.can_access_cameras = true
```

Fonctions initiales :

- afficher la liste des cameras disponibles ;
- afficher un flux ou snapshot ;
- masquer totalement la page pour les utilisateurs sans permission.

Regles :

- les cameras ne doivent pas etre exposees directement sur Internet.
- l'API HomeHub sert d'intermediaire.
- acces uniquement apres login + OTP.

## 8. Page administration

Visible seulement pour :

```text
role = admin
```

Fonctions initiales :

- lister les utilisateurs ;
- creer un utilisateur ;
- desactiver un utilisateur ;
- changer le role ;
- activer/desactiver `can_access_cameras` ;
- reinitialiser l'OTP si necessaire.

## 9. Modele utilisateur

Champs proposes :

```text
id
username
display_name
password_hash
role
can_access_cameras
otp_secret
otp_enabled
is_active
created_at
updated_at
last_login_at
```

## 10. Routes API proposees

Auth :

```text
POST /auth/login
POST /auth/otp
POST /auth/logout
GET  /auth/me
```

Accueil :

```text
GET /me/modules
```

Fichiers :

```text
GET    /files
GET    /files/list?path=
POST   /files/folder
POST   /files/upload
GET    /files/download?path=
PATCH  /files/rename
DELETE /files/delete
```

Cameras :

```text
GET /cameras
GET /cameras/{camera_id}/snapshot
GET /cameras/{camera_id}/stream
```

Admin :

```text
GET    /admin/users
POST   /admin/users
PATCH  /admin/users/{user_id}
POST   /admin/users/{user_id}/reset-otp
```

## 11. Premier ecran a coder

Ordre recommande :

1. API FastAPI avec `/health`.
2. Modele utilisateur local.
3. Login mot de passe.
4. OTP.
5. Page accueil avec modules autorises.
6. Page fichiers limitee a l'espace utilisateur.
7. Page cameras avec controle `can_access_cameras`.
8. Page admin.

## 12. Decision importante

Le stockage fichier doit etre organise par utilisateur des le debut.

Exemple :

```text
family-files/
  romain/
  user-2/
  user-3/
  user-4/
```

Ca evite de devoir refaire la logique de permissions plus tard.
