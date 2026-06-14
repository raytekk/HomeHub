# Mise en place du bot Discord

Ce guide explique ce que tu dois faire manuellement dans Discord pour preparer le bot.

## 1. Creer l'application Discord

1. Va sur le portail Discord Developer :
   `https://discord.com/developers/applications`
2. Clique sur `New Application`.
3. Donne un nom, par exemple `HomeHub`.
4. Ouvre l'application creee.

## 2. Creer le bot

1. Dans le menu de gauche, va dans `Bot`.
2. Clique sur `Add Bot` si Discord le demande.
3. Active ces options si necessaire :
   - `Message Content Intent`
   - `Server Members Intent` uniquement si on en a besoin plus tard
4. Clique sur `Reset Token` ou `View Token`.
5. Copie le token.
6. Colle-le plus tard dans `.env`, jamais dans le code.

Important : le token est comme un mot de passe. Si quelqu'un l'a, il controle le bot.

## 3. Inviter le bot sur ton serveur

1. Dans le menu de gauche, va dans `OAuth2`.
2. Va dans `URL Generator`.
3. Dans `Scopes`, coche :
   - `bot`
   - `applications.commands` si on ajoute des slash commands plus tard
4. Dans `Bot Permissions`, coche au minimum :
   - `View Channels`
   - `Send Messages`
   - `Read Message History`
   - `Attach Files`
5. Copie l'URL generee.
6. Ouvre l'URL dans ton navigateur.
7. Choisis ton serveur Discord.
8. Valide l'invitation.

## 4. Creer les salons Discord

Creer ces salons texte :

```text
depot-petits-fichiers
supervision-connexions
wake-on-lan
supervision-raspberry
```

Roles conseilles :

- `HomeHub Admin`
- `HomeHub Famille`

Permissions conseillees :

- Seuls les utilisateurs de confiance peuvent ecrire dans `wake-on-lan`.
- Seuls les utilisateurs autorises peuvent poster dans `depot-petits-fichiers`.
- Les salons de supervision peuvent etre visibles seulement par toi ou les admins.

## 5. Recuperer les IDs Discord

Il faut recuperer :

- l'ID du serveur ;
- l'ID de chaque salon ;
- l'ID des utilisateurs autorises.

Pour afficher les IDs :

1. Dans Discord, va dans `Parametres utilisateur`.
2. Va dans `Avances`.
3. Active `Mode developpeur`.

Ensuite :

- clic droit sur le serveur -> `Copier l'identifiant du serveur` ;
- clic droit sur un salon -> `Copier l'identifiant du salon` ;
- clic droit sur un utilisateur -> `Copier l'identifiant de l'utilisateur`.

## 6. Remplir le fichier `.env`

Copie `.env.example` vers `.env`, puis remplis :

```text
DISCORD_TOKEN=token_du_bot
DISCORD_GUILD_ID=id_du_serveur
DISCORD_ALLOWED_USER_IDS=id_user_1,id_user_2,id_user_3,id_user_4
DISCORD_CHANNEL_FILE_DEPOSIT_ID=id_salon_depot
DISCORD_CHANNEL_LOGIN_LOGS_ID=id_salon_connexions
DISCORD_CHANNEL_WOL_ID=id_salon_wol
DISCORD_CHANNEL_MONITORING_ID=id_salon_supervision
```

## 7. Premier comportement attendu du bot

Au debut, le bot doit seulement faire ceci :

1. Lire les messages du salon `depot-petits-fichiers`.
2. Ignorer les autres salons.
3. Verifier que l'auteur est dans `DISCORD_ALLOWED_USER_IDS`.
4. Verifier que le message contient une piece jointe.
5. Refuser les fichiers trop gros.
6. Refuser les extensions interdites.
7. Telecharger le fichier dans le dossier `discord-inbox`.
8. Repondre dans Discord avec une confirmation.

## 8. Regles de securite importantes

- Ne donne jamais au bot la permission `Administrator`.
- Ne poste jamais le token dans Discord.
- Ne mets jamais le token dans Git.
- Verifie les IDs Discord, pas les pseudos.
- Garde une limite de taille stricte pour les fichiers.
- N'autorise pas les fichiers `.exe`, `.bat`, `.cmd`, `.ps1`, `.sh`.
