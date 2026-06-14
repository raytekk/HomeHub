# Interface web HomeHub

La premiere interface web est integree a FastAPI.

## Routes

```text
/login
/otp
/home
/web/files
```

Les routes cameras et admin sont affichees selon les permissions, mais ne sont pas encore implementees.

## Lancer

```powershell
cd C:\Users\Romain\Desktop\Perso\Automatisation\homehub\apps\api
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Puis ouvrir :

```text
http://127.0.0.1:8000/login
```

## Fonctionnalites disponibles

- connexion utilisateur ;
- verification OTP ;
- accueil avec modules visibles selon permissions ;
- espace fichiers personnel ;
- creation de dossier ;
- upload de fichier ;
- telechargement ;
- renommage ;
- suppression.

Chaque utilisateur est limite a son propre dossier :

```text
homehub/storage/family-files/<username>/
```
