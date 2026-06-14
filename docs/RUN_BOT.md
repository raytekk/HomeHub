# Lancer le bot Discord HomeHub

Ce document explique comment lancer le bot Discord en local sur Windows et plus tard sur le Raspberry Pi.

## 1. Pre-requis

Le fichier suivant doit exister :

```text
homehub/.env
```

Il doit contenir au minimum :

```env
DISCORD_TOKEN=
DISCORD_GUILD_ID=
DISCORD_ALLOWED_USER_IDS=
DISCORD_CHANNEL_FILE_DEPOSIT_ID=
DISCORD_CHANNEL_WOL_ID=
DISCORD_INBOX_DIR=
DISCORD_BOT_LOG_FILE=
```

## 2. Lancement Windows

Depuis PowerShell, place-toi dans le dossier `homehub` :

```powershell
cd C:\Users\Romain\Desktop\Perso\Automatisation\homehub
```

Puis lance :

```powershell
.\infra\scripts\run-bot.ps1
```

Le script :

- cree `.venv` si besoin ;
- installe les dependances ;
- lance le bot Discord.

## 3. Lancement manuel Windows

Si tu veux lancer sans script :

```powershell
cd C:\Users\Romain\Desktop\Perso\Automatisation\homehub\apps\discord-bot
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m bot.main
```

Si `.venv` n'existe pas :

```powershell
py -3.12 -m venv .venv
```

## 4. Lancement Linux / Raspberry Pi

Sur le Raspberry, place-toi dans le dossier du projet :

```bash
cd /opt/homehub
```

Puis lance :

```bash
chmod +x infra/scripts/run-bot.sh
./infra/scripts/run-bot.sh
```

Le script :

- cree `.venv` si besoin ;
- installe les dependances ;
- lance le bot Discord.

## 5. Verifier que le bot tourne

Dans le terminal, tu dois voir un message du style :

```text
HomeHub Discord bot connected as ...
File deposit channel ID: ...
Inbox directory: ...
Log file: ...
```

Ensuite, poste un fichier dans le salon Discord de depot.

## 6. Verifier les fichiers recus

Sur Windows, si `DISCORD_INBOX_DIR=storage/discord-inbox` :

```text
homehub/storage/discord-inbox
```

Sur Raspberry :

```text
/srv/homehub/storage/discord-inbox
```

## 7. Verifier les logs

Sur Windows, si `DISCORD_BOT_LOG_FILE=logs/discord-bot.log` :

```text
homehub/logs/discord-bot.log
```

Sur Raspberry :

```text
/srv/homehub/logs/discord-bot.log
```

## 8. Arreter le bot

Dans le terminal ou le bot tourne :

```text
Ctrl+C
```

## 9. Probleme courant : PowerShell bloque l'activation

Si PowerShell refuse :

```powershell
.\.venv\Scripts\Activate.ps1
```

Ce n'est pas bloquant. Les scripts utilisent directement :

```powershell
.\.venv\Scripts\python.exe
```

Donc ils n'ont pas besoin d'activer le venv.
