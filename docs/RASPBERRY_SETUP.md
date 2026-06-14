# Preparation manuelle du Raspberry Pi

Ce document liste tout ce qu'il faudra faire manuellement quand tu auras le Raspberry Pi.

## 1. Materiel conseille

- Raspberry Pi 5, idealement 8 Go de RAM.
- Alimentation officielle.
- Carte microSD de qualite ou SSD USB pour le systeme.
- Disque dur externe ou SSD externe pour les donnees.
- Cable Ethernet.
- Boitier ventile.
- Optionnel mais utile : petit onduleur.

## 2. Installer le systeme

1. Telecharge `Raspberry Pi Imager`.
2. Choisis `Raspberry Pi OS Lite 64-bit`.
3. Avant d'ecrire l'image, configure :
   - hostname : `homehub`
   - utilisateur : ton utilisateur admin
   - SSH active
   - cle SSH si possible
   - timezone : `Europe/Paris`
   - locale/clavier selon ton besoin
4. Ecris l'image sur la microSD ou le SSD.
5. Branche le Raspberry en Ethernet.
6. Demarre le Raspberry.

## 3. Premiere connexion SSH

Depuis ton PC :

```bash
ssh utilisateur@homehub.local
```

Si `homehub.local` ne marche pas, trouve l'IP dans ta box Internet puis :

```bash
ssh utilisateur@IP_DU_RASPBERRY
```

## 4. Mettre a jour le systeme

Sur le Raspberry :

```bash
sudo apt update
sudo apt upgrade -y
sudo reboot
```

Reconnecte-toi apres le redemarrage.

## 5. Securiser SSH

Recommandations :

- utiliser une cle SSH ;
- desactiver la connexion root ;
- eviter le mot de passe si tu as une cle SSH ;
- ne pas exposer SSH directement sur Internet.

Fichier a modifier :

```bash
sudo nano /etc/ssh/sshd_config
```

Valeurs recommandees :

```text
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
```

Puis :

```bash
sudo systemctl restart ssh
```

Attention : ne desactive pas `PasswordAuthentication` tant que tu n'as pas teste que ta cle SSH fonctionne.

## 6. Fixer l'adresse IP locale

Le plus simple :

1. Va dans l'interface de ta box Internet.
2. Trouve le Raspberry Pi dans les appareils connectes.
3. Cree un bail DHCP statique.
4. Exemple d'IP : `192.168.1.20`.

Evite de configurer l'IP directement dans le Raspberry au debut, la reservation DHCP est plus simple.

## 7. Installer les outils de base

```bash
sudo apt install -y git curl wget unzip htop ufw fail2ban python3 python3-venv python3-pip
```

## 8. Configurer le pare-feu

Si tu utilises SSH :

```bash
sudo ufw allow ssh
sudo ufw enable
sudo ufw status
```

Plus tard, si interface web locale :

```bash
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
```

Si tu utilises Tailscale, on adaptera les regles plus proprement.

## 9. Installer Docker

Recommandation pour le projet : Docker Compose.

Commande officielle typique :

```bash
curl -fsSL https://get.docker.com | sh
```

Puis ajoute ton utilisateur au groupe Docker :

```bash
sudo usermod -aG docker $USER
```

Ensuite :

```bash
sudo reboot
```

Apres redemarrage :

```bash
docker version
docker compose version
```

## 10. Preparer les dossiers HomeHub

Creer les dossiers applicatifs :

```bash
sudo mkdir -p /opt/homehub
sudo mkdir -p /srv/homehub/storage/discord-inbox
sudo mkdir -p /srv/homehub/storage/family-files
sudo mkdir -p /srv/homehub/storage/camera-snapshots
sudo mkdir -p /srv/homehub/storage/backups
sudo mkdir -p /srv/homehub/logs
```

Donner les droits a ton utilisateur :

```bash
sudo chown -R $USER:$USER /opt/homehub
sudo chown -R $USER:$USER /srv/homehub
```

## 11. Preparer le disque dur externe

Brancher le disque puis trouver son nom :

```bash
lsblk
```

Exemple possible :

```text
sda
└─sda1
```

Si le disque est neuf, il faudra le formater. Attention : le formatage efface tout.

Exemple en ext4 :

```bash
sudo mkfs.ext4 /dev/sda1
```

Creer le point de montage :

```bash
sudo mkdir -p /srv/homehub/storage
```

Recuperer l'UUID :

```bash
sudo blkid
```

Modifier `/etc/fstab` :

```bash
sudo nano /etc/fstab
```

Ajouter une ligne du style :

```text
UUID=TON_UUID /srv/homehub/storage ext4 defaults,nofail 0 2
```

Tester :

```bash
sudo mount -a
df -h
```

Puis recreer les sous-dossiers si besoin :

```bash
mkdir -p /srv/homehub/storage/discord-inbox
mkdir -p /srv/homehub/storage/family-files
mkdir -p /srv/homehub/storage/camera-snapshots
mkdir -p /srv/homehub/storage/backups
```

## 12. Installer Tailscale

Recommandation forte : utiliser Tailscale pour eviter d'exposer l'interface web directement sur Internet.

Installation :

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
```

Ensuite, connecte-toi avec ton compte et verifie que le Raspberry apparait dans ton reseau Tailscale.

## 13. Recuperer le code du projet

Deux options.

Option Git :

```bash
cd /opt/homehub
git clone URL_DU_DEPOT .
```

Option copie manuelle :

- copier le dossier `homehub` depuis ton PC vers `/opt/homehub`.

Exemple avec `scp` depuis ton PC :

```bash
scp -r homehub utilisateur@homehub.local:/opt/homehub
```

## 14. Creer le fichier `.env`

Dans `/opt/homehub` :

```bash
cp .env.example .env
nano .env
```

Remplir au minimum :

```text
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
WOL_MACHINES_FILE=/opt/homehub/config/wol_machines.json
```

## 16. Preparer Wake on LAN

Le fichier de configuration des machines est :

```text
config/wol_machines.json
```

Pour chaque PC a demarrer, il faudra renseigner :

```json
{
  "name": "pc-romain",
  "mac_address": "AA:BB:CC:DD:EE:FF",
  "broadcast_address": "192.168.1.255",
  "port": 9,
  "enabled": true,
  "allowed_discord_user_ids": [123456789012345678]
}
```

Avant de tester, il faudra aussi activer Wake on LAN dans le BIOS/UEFI du PC et dans les options de la carte reseau.

Pour l'installation finale des services HomeHub, voir :

```text
docs/RASPBERRY_DEPLOYMENT.md
```

## 17. Premier lancement du bot Discord

Au debut, on lancera probablement le bot a la main pour tester :

```bash
cd /opt/homehub/apps/discord-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m bot.main
```

Quand le bot fonctionnera, on le passera en service `systemd` ou en conteneur Docker.

## 18. Service systemd futur

Le but sera d'avoir un service comme :

```bash
sudo systemctl start homehub-discord-bot
sudo systemctl status homehub-discord-bot
sudo systemctl enable homehub-discord-bot
```

Les fichiers de service seront ajoutes dans :

```text
infra/systemd/
```

## 19. Sauvegardes

A prevoir rapidement :

- sauvegarde de `.env` dans un endroit prive ;
- sauvegarde de la base de donnees ;
- sauvegarde des fichiers importants ;
- test de restauration.

Important : le disque branche au Raspberry n'est pas une vraie sauvegarde s'il est le seul exemplaire.

## 20. Verification finale de base

Quand tout est pret, verifier :

```bash
hostname
ip a
df -h
docker version
docker compose version
sudo ufw status
systemctl status ssh
```

Puis tester :

1. Poster un petit PDF dans Discord.
2. Verifier qu'il arrive dans `/srv/homehub/storage/discord-inbox`.
3. Verifier que le bot repond dans Discord.
4. Redemarrer le Raspberry.
5. Verifier que le stockage est toujours monte.

## 21. Ce qu'il ne faut pas faire

- Ne pas exposer directement FastAPI ou le bot sur Internet.
- Ne pas donner `Administrator` au bot Discord.
- Ne pas stocker le token Discord dans Git.
- Ne pas ouvrir plein de ports sur la box.
- Ne pas brancher les cameras directement sur Internet.
- Ne pas desactiver le mot de passe SSH avant d'avoir teste la cle SSH.
