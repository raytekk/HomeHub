# Recuperation admin

Si tu perds a la fois :

- le mot de passe admin ;
- l'acces OTP admin ;

tu peux recuperer le compte uniquement avec un acces local a la machine qui heberge HomeHub.

Cette recuperation n'est pas exposee dans l'interface web.

## Sur Windows en dev

Depuis le dossier API :

```powershell
cd C:\Users\Romain\Desktop\Perso\Automatisation\homehub\apps\api
.\.venv\Scripts\python.exe scripts\reset_admin_credentials.py
```

Le script demande :

- le username admin ;
- le nouveau mot de passe ;
- confirmation du mot de passe.

Il genere ensuite :

- un nouveau secret OTP ;
- une URI OTP ;
- une data URI contenant un QR code.

## Sur Raspberry

```bash
cd /opt/homehub/apps/api
sudo -u homehub .venv/bin/python scripts/reset_admin_credentials.py
```

## Important

- le nouveau mot de passe remplace l'ancien ;
- le nouvel OTP remplace l'ancien ;
- l'ancien code OTP ne fonctionnera plus ;
- garde ce script utilisable seulement en acces local/SSH securise.
