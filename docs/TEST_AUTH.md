# Tester simplement l'utilisateur admin

Swagger est pratique, mais pour le flux login + OTP ce n'est pas tres confortable.

Le plus simple est d'utiliser le script :

```text
infra/scripts/test-api-auth.ps1
```

## 1. Lancer l'API

Dans un premier terminal :

```powershell
cd C:\Users\Romain\Desktop\Perso\Automatisation\homehub\apps\api
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

## 2. Lancer le test auth

Dans un deuxieme terminal :

```powershell
cd C:\Users\Romain\Desktop\Perso\Automatisation\homehub
.\infra\scripts\test-api-auth.ps1
```

Le script demande :

- username ;
- password ;
- code OTP.

Puis il teste automatiquement :

```text
POST /auth/login
POST /auth/otp
GET  /auth/me
```

## 3. Important sur l'OTP

Si tu rates le code OTP, il faut refaire le login, car le `challenge_token` est consomme.

Le script gere ca plus simplement : relance juste le script.

## 4. Erreurs normales observees

`409 Conflict` sur `/auth/bootstrap-admin` :

- normal si l'admin existe deja.

`405 Method Not Allowed` sur `/auth/login` :

- normal si tu ouvres `/auth/login` directement dans le navigateur ;
- cette route accepte seulement `POST`.

`401 Unauthorized` sur `/auth/otp` :

- code OTP incorrect ;
- challenge expire ;
- challenge deja consomme par un essai rate ;
- heure de la machine ou du telephone pas synchronisee.
