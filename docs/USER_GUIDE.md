# Guide utilisateur HomeHub

Ce guide resume comment utiliser HomeHub au quotidien.

## 1. Lancer l'API web en developpement

Depuis Windows :

```powershell
cd C:\Users\Romain\Desktop\Perso\Automatisation\homehub\apps\api
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Ouvrir ensuite :

```text
http://127.0.0.1:8000/login
```

## 2. Lancer le bot Discord en developpement

Depuis Windows :

```powershell
cd C:\Users\Romain\Desktop\Perso\Automatisation\homehub
.\infra\scripts\run-bot.ps1
```

Si PowerShell bloque les scripts :

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\infra\scripts\run-bot.ps1
```

## 3. Connexion web

1. Aller sur :

```text
http://127.0.0.1:8000/login
```

2. Entrer :

- username ;
- mot de passe.

3. Entrer le code OTP.

4. Arriver sur la page d'accueil.

## 4. Page accueil

La page accueil affiche les modules disponibles :

- `Fichiers`
- `Cameras` si l'utilisateur a l'autorisation ;
- `Administration` si l'utilisateur est admin.

## 5. Fichiers

La page fichiers est ici :

```text
/web/files
```

Chaque utilisateur a son propre espace.

Exemple :

```text
homehub/storage/family-files/admin/
homehub/storage/family-files/romain/
```

Actions disponibles :

- creer un dossier ;
- envoyer un fichier ;
- telecharger un fichier ;
- renommer ;
- supprimer.

La suppression demande une confirmation.

Important : un utilisateur ne peut pas sortir de son propre dossier.

## 6. Administration utilisateurs

La page admin est ici :

```text
/web/admin
```

Elle est visible uniquement pour les admins.

Actions disponibles :

- creer un utilisateur ;
- choisir le role `user` ou `admin` ;
- activer/desactiver l'acces cameras ;
- activer/desactiver un compte ;
- changer le mot de passe ;
- reinitialiser l'OTP ;
- supprimer un utilisateur.

## 7. Creation utilisateur

Dans `/web/admin` :

1. Remplir :
   - username ;
   - nom affiche ;
   - mot de passe initial ;
   - role ;
   - acces cameras ou non.
2. Cliquer sur `Creer`.
3. Scanner le QR code OTP affiche.

Le QR code est le moyen le plus simple d'ajouter le compte dans une application OTP.

Applications OTP possibles :

- Aegis ;
- 2FAS ;
- Google Authenticator ;
- Authy.

## 8. Reset OTP

Dans `/web/admin`, bouton :

```text
Reset OTP
```

Cela genere un nouveau QR code.

Important :

- l'ancien OTP ne fonctionnera plus ;
- il faut scanner le nouveau QR code dans l'application OTP.

## 9. Changement de mot de passe

Dans `/web/admin`, pour chaque utilisateur :

1. Entrer un nouveau mot de passe.
2. Cliquer sur `Changer MDP`.

Le mot de passe doit faire au moins 12 caracteres.

## 10. Suppression utilisateur

Dans `/web/admin`, bouton :

```text
Supprimer
```

Une confirmation est demandee.

La suppression retire le compte utilisateur, mais ne supprime pas automatiquement ses fichiers.

## 11. Cameras

La page cameras est ici :

```text
/web/cameras
```

Elle est visible uniquement si l'utilisateur a :

```text
can_access_cameras = true
```

Les cameras sont configurees dans :

```text
homehub/config/cameras.json
```

Exemple :

```json
{
  "cameras": [
    {
      "id": "entree",
      "name": "Entree",
      "enabled": true,
      "location": "Maison",
      "snapshot_url": "http://192.168.1.50/snapshot.jpg",
      "stream_url": "http://192.168.1.50/"
    }
  ]
}
```

## 12. Bot Discord - depot de fichiers

Dans Discord, poster un fichier dans le salon configure par :

```env
DISCORD_CHANNEL_FILE_DEPOSIT_ID=
```

Le bot :

- verifie l'utilisateur ;
- verifie la taille ;
- verifie l'extension ;
- stocke le fichier dans `DISCORD_INBOX_DIR` ;
- repond dans Discord.

## 13. Bot Discord - Wake on LAN

Configuration :

```text
homehub/config/wol_machines.json
```

Commande :

```text
!wol pc-romain
```

La machine doit avoir :

- une adresse MAC renseignee ;
- `enabled: true` ;
- l'utilisateur Discord autorise.

## 14. Notifications Discord de connexion web

Quand une connexion web reussit, HomeHub peut envoyer une notification Discord.

Variables utilisees :

```env
DISCORD_TOKEN=
DISCORD_CHANNEL_LOGIN_LOGS_ID=
```

## 15. Logs

Logs bot Discord :

```text
homehub/logs/discord-bot.log
```

Logs API :

```text
homehub/logs/api.log
```

Sur Raspberry, ce sera plutot :

```text
/srv/homehub/logs/discord-bot.log
/srv/homehub/logs/api.log
```

## 16. Recuperation admin

Si tu perds le mot de passe admin et l'OTP admin, utilise le script local :

```powershell
cd C:\Users\Romain\Desktop\Perso\Automatisation\homehub\apps\api
.\.venv\Scripts\python.exe scripts\reset_admin_credentials.py
```

Sur Raspberry :

```bash
cd /opt/homehub/apps/api
sudo -u homehub .venv/bin/python scripts/reset_admin_credentials.py
```

Le script genere :

- un nouveau mot de passe ;
- un nouveau secret OTP ;
- une URI/QR data URI OTP.

## 17. Raspberry

Quand le Raspberry sera disponible, suivre :

```text
docs/RASPBERRY_SETUP.md
docs/RASPBERRY_DEPLOYMENT.md
```

Objectif final :

- API web lancee au demarrage ;
- bot Discord lance au demarrage ;
- stockage sur disque externe ;
- acces distant via VPN/Tailscale ;
- supervision via Zabbix.

## 18. Regles de securite importantes

- ne pas exposer directement l'interface web sur Internet ;
- utiliser Tailscale ou WireGuard pour l'acces distant ;
- ne jamais partager `.env` ;
- ne jamais partager `users.json` ;
- proteger les secrets OTP ;
- garder le Raspberry a jour ;
- ne pas donner la permission Discord `Administrator` au bot.
