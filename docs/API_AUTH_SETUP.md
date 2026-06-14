# Authentification API HomeHub

Ce document decrit la premiere version de l'authentification web.

## 1. Ce qui existe

L'API contient maintenant :

- creation du premier admin ;
- hash du mot de passe avec Argon2 ;
- generation d'un secret OTP ;
- login avec identifiant + mot de passe ;
- validation OTP ;
- session bearer temporaire ;
- endpoint `/auth/me`.

## 2. Stockage actuel

Pour demarrer simplement, les utilisateurs sont stockes dans :

```text
homehub/data/users.json
```

Sur le Raspberry, on pourra utiliser :

```text
/opt/homehub/data/users.json
```

Plus tard, on pourra migrer vers PostgreSQL.

## 3. Lancer l'API en local

Depuis Windows :

```powershell
cd C:\Users\Romain\Desktop\Perso\Automatisation\homehub\apps\api
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

L'API sera disponible ici :

```text
http://127.0.0.1:8000
```

Documentation interactive :

```text
http://127.0.0.1:8000/docs
```

## 4. Creer le premier admin

Appeler :

```text
POST /auth/bootstrap-admin
```

Exemple JSON :

```json
{
  "username": "romain",
  "display_name": "Romain",
  "password": "un-mot-de-passe-tres-long",
  "can_access_cameras": true
}
```

La reponse contient :

- `otp_secret`
- `otp_provisioning_uri`

Il faudra ajouter ce compte dans une application OTP comme Aegis, 2FAS, Google Authenticator ou Authy.

Important : cette route ne marche que tant qu'il n'y a aucun utilisateur.

## 5. Se connecter

Etape 1 :

```text
POST /auth/login
```

Exemple :

```json
{
  "username": "romain",
  "password": "un-mot-de-passe-tres-long"
}
```

La reponse donne un `challenge_token`.

Etape 2 :

```text
POST /auth/otp
```

Exemple :

```json
{
  "challenge_token": "TOKEN_RECU",
  "code": "123456"
}
```

La reponse donne un `access_token`.

## 6. Tester la session

Appeler :

```text
GET /auth/me
```

Avec le header :

```text
Authorization: Bearer ACCESS_TOKEN
```

## 7. Limites volontaires de cette premiere version

- les sessions sont en memoire ;
- un redemarrage de l'API deconnecte les utilisateurs ;
- pas encore de page web ;
- pas encore de rate limit ;
- pas encore de reset OTP admin.

Ces points seront traites dans les prochaines etapes.
