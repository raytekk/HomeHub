# Publier temporairement sur GitHub pour le design

Objectif : mettre le projet sur GitHub quelques temps pour travailler le frontend avec un outil de design, sans exposer de secrets.

## 1. Fichiers a ne jamais publier

Ne jamais publier :

```text
.env
data/users.json
logs/*
storage/discord-inbox/*
storage/family-files/*
storage/camera-snapshots/*
storage/backups/*
```

Le fichier `.gitignore` est deja configure pour les exclure.

## 2. Fichiers OK a publier

OK :

```text
.env.example
apps/
config/
docs/
infra/
README.md
storage/README.md
storage/**/.gitkeep
data/.gitkeep
logs/.gitkeep
```

## 3. Avant de creer le repo

Depuis le dossier `homehub` :

```powershell
git init
git status --ignored
```

Verifier que ces fichiers apparaissent ignores :

```text
.env
data/users.json
logs/api.log
logs/discord-bot.log
storage/discord-inbox/...
storage/family-files/...
```

## 4. Ajouter les fichiers

```powershell
git add .
git status
```

Avant de commit, verifier que `.env` et `users.json` ne sont pas dans la liste.

## 5. Commit initial

```powershell
git commit -m "Initial HomeHub project"
```

## 6. Creer le repo GitHub

Recommandation :

- repo prive si possible ;
- si repo public temporaire, verifier deux fois qu'aucun secret n'est inclus.

Puis :

```powershell
git remote add origin URL_DU_REPO
git branch -M main
git push -u origin main
```

## 7. Apres passage sur GitHub

Si le repo a ete public meme temporairement :

- considere les secrets comme sensibles ;
- regenere le token Discord si tu as le moindre doute ;
- ne pousse jamais `.env`.

## 8. Pour Claude Design

Indique que l'interface actuelle est dans :

```text
apps/api/app/web/templates/
```

Et que le style principal est dans :

```text
apps/api/app/web/templates/base.html
```

Demande un design serveur HTML/Jinja compatible FastAPI, sans introduire de secret ni changer la logique backend.
