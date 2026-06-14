# HomeHub

HomeHub est le projet qui relie Discord, un Raspberry Pi, du stockage local, une interface web securisee et des fonctions maison comme Wake on LAN, cameras et supervision.

## Structure

```text
homehub/
  apps/
    api/              Backend web et API securisee
    discord-bot/      Bot Discord pour fichiers, notifications et commandes
    web/              Interface web future
  config/             Configuration locale, dont Wake on LAN
  infra/
    caddy/            Reverse proxy et HTTPS
    systemd/          Services Linux
    scripts/          Scripts d'installation et maintenance
  storage/
    discord-inbox/    Petits fichiers recus depuis Discord
    family-files/     Gros fichiers geres depuis l'interface web
    camera-snapshots/ Images ou captures cameras
    backups/          Sauvegardes
  logs/               Logs locaux des services HomeHub
  docs/
    DISCORD_BOT_SETUP.md
    RASPBERRY_SETUP.md
```

## Ordre conseille

1. Preparer le Raspberry Pi et le stockage.
2. Creer le bot Discord depuis le portail Discord Developer.
3. Configurer `.env` a partir de `.env.example`.
4. Coder puis lancer le bot Discord minimal.
5. Ajouter ensuite l'interface web avec login, mot de passe et OTP.

## Documents importants

- `docs/USER_GUIDE.md` : guide global d'utilisation.
- `docs/RASPBERRY_SETUP.md` : tout ce qu'il faudra faire manuellement sur le Raspberry Pi.
- `docs/DISCORD_BOT_SETUP.md` : creation et configuration du bot Discord.
- `docs/RUN_BOT.md` : commandes et scripts pour lancer le bot.
- `docs/WEB_INTERFACE_SPEC.md` : specification de l'interface web.
- `docs/API_AUTH_SETUP.md` : creation du premier admin et test de l'auth API.
- `docs/TEST_AUTH.md` : test simple du login admin avec OTP.
- `docs/API_FILES_SETUP.md` : routes de gestion des fichiers utilisateur.
- `docs/WEB_UI_SETUP.md` : interface web integree a FastAPI.
- `docs/WEB_ADMIN_SETUP.md` : administration des utilisateurs.
- `docs/WEB_CAMERAS_SETUP.md` : configuration de la page cameras.
- `docs/RASPBERRY_DEPLOYMENT.md` : installation des services sur Raspberry Pi.
- `docs/ADMIN_RECOVERY.md` : recuperation locale d'un admin si mot de passe et OTP sont perdus.
- `docs/EXTERNAL_ACCESS_PLAN.md` : strategie d'acces externe sans VPN.
- `docs/GITHUB_DESIGN_WORKFLOW.md` : publier temporairement sur GitHub sans secrets.
- `../ARCHITECTURE_MAISON_DISCORD.md` : architecture globale du projet.
