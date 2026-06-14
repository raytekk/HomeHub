# Deploiement Raspberry Pi

Ce guide explique comment installer HomeHub sur le Raspberry Pi quand le projet sera pret a tourner en continu.

## 1. Chemins utilises

Code :

```text
/opt/homehub
```

Stockage :

```text
/srv/homehub/storage
```

Logs :

```text
/srv/homehub/logs
```

Services :

```text
homehub-api.service
homehub-discord-bot.service
```

## 2. Creer l'utilisateur systeme

Sur le Raspberry :

```bash
sudo useradd --system --create-home --home-dir /opt/homehub --shell /usr/sbin/nologin homehub
```

Si l'utilisateur existe deja, ce n'est pas grave.

## 3. Creer les dossiers

```bash
sudo mkdir -p /opt/homehub
sudo mkdir -p /srv/homehub/storage/discord-inbox
sudo mkdir -p /srv/homehub/storage/family-files
sudo mkdir -p /srv/homehub/storage/camera-snapshots
sudo mkdir -p /srv/homehub/storage/backups
sudo mkdir -p /srv/homehub/logs
```

Donner les droits :

```bash
sudo chown -R homehub:homehub /opt/homehub
sudo chown -R homehub:homehub /srv/homehub
```

## 4. Copier le projet

Depuis ton PC, copier le dossier `homehub` vers le Raspberry.

Exemple :

```bash
scp -r homehub/* utilisateur@homehub.local:/tmp/homehub-copy/
```

Puis sur le Raspberry :

```bash
sudo rsync -a /tmp/homehub-copy/ /opt/homehub/
sudo chown -R homehub:homehub /opt/homehub
```

Alternative : utiliser Git plus tard si tu mets le projet dans un depot prive.

## 5. Creer le fichier `.env`

Sur le Raspberry :

```bash
sudo nano /opt/homehub/.env
```

Valeurs importantes :

```env
DISCORD_TOKEN=
DISCORD_GUILD_ID=
DISCORD_ALLOWED_USER_IDS=
DISCORD_CHANNEL_FILE_DEPOSIT_ID=
DISCORD_CHANNEL_LOGIN_LOGS_ID=
DISCORD_CHANNEL_WOL_ID=
DISCORD_CHANNEL_MONITORING_ID=

STORAGE_ROOT=/srv/homehub/storage
DISCORD_INBOX_DIR=/srv/homehub/storage/discord-inbox
DISCORD_BOT_LOG_FILE=/srv/homehub/logs/discord-bot.log
API_LOG_FILE=/srv/homehub/logs/api.log

WOL_MACHINES_FILE=/opt/homehub/config/wol_machines.json
CAMERAS_FILE=/opt/homehub/config/cameras.json
USERS_FILE=/opt/homehub/data/users.json
FAMILY_FILES_DIR=/srv/homehub/storage/family-files
```

Donner les droits :

```bash
sudo chown homehub:homehub /opt/homehub/.env
sudo chmod 600 /opt/homehub/.env
```

## 6. Installer les dependances Python API

```bash
sudo -u homehub python3 -m venv /opt/homehub/apps/api/.venv
sudo -u homehub /opt/homehub/apps/api/.venv/bin/python -m pip install --upgrade pip
sudo -u homehub /opt/homehub/apps/api/.venv/bin/python -m pip install -r /opt/homehub/apps/api/requirements.txt
```

## 7. Installer les dependances Python bot Discord

```bash
sudo -u homehub python3 -m venv /opt/homehub/apps/discord-bot/.venv
sudo -u homehub /opt/homehub/apps/discord-bot/.venv/bin/python -m pip install --upgrade pip
sudo -u homehub /opt/homehub/apps/discord-bot/.venv/bin/python -m pip install -r /opt/homehub/apps/discord-bot/requirements.txt
```

## 8. Installer les services systemd

Copier les services :

```bash
sudo cp /opt/homehub/infra/systemd/homehub-api.service /etc/systemd/system/homehub-api.service
sudo cp /opt/homehub/infra/systemd/homehub-discord-bot.service /etc/systemd/system/homehub-discord-bot.service
```

Recharger systemd :

```bash
sudo systemctl daemon-reload
```

Activer au demarrage :

```bash
sudo systemctl enable homehub-api
sudo systemctl enable homehub-discord-bot
```

Demarrer :

```bash
sudo systemctl start homehub-api
sudo systemctl start homehub-discord-bot
```

## 9. Verifier les services

```bash
sudo systemctl status homehub-api
sudo systemctl status homehub-discord-bot
```

Logs API :

```bash
journalctl -u homehub-api -f
```

Logs bot Discord :

```bash
journalctl -u homehub-discord-bot -f
```

Log fichier du bot :

```bash
tail -f /srv/homehub/logs/discord-bot.log
```

## 10. Tester l'interface web

Depuis le reseau local :

```text
http://IP_DU_RASPBERRY:8000/login
```

Recommandation :

- au debut, ne pas exposer ce port sur Internet ;
- utiliser Tailscale ou WireGuard pour l'acces distant.

## 11. Commandes utiles

Redemarrer l'API :

```bash
sudo systemctl restart homehub-api
```

Redemarrer le bot :

```bash
sudo systemctl restart homehub-discord-bot
```

Arreter :

```bash
sudo systemctl stop homehub-api
sudo systemctl stop homehub-discord-bot
```

Voir si les services sont actifs :

```bash
systemctl is-active homehub-api
systemctl is-active homehub-discord-bot
```

## 12. Notes securite

- ne pas exposer directement `:8000` sur Internet ;
- proteger `/opt/homehub/.env` avec `chmod 600` ;
- garder `users.json` prive ;
- utiliser Tailscale/VPN pour acceder a l'interface depuis l'exterieur ;
- garder le Raspberry a jour.
