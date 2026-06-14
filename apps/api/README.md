# API HomeHub

Backend web futur.

Responsabilites prevues :

- authentification web ;
- OTP ;
- gestion utilisateurs ;
- explorateur de fichiers ;
- acces cameras ;
- Wake on LAN ;
- notifications Discord ;
- logs d'audit.

Specification fonctionnelle : `../../docs/WEB_INTERFACE_SPEC.md`.

Premier lancement local futur :

```powershell
cd homehub\apps\api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```
