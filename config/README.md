# Configuration HomeHub

Ce dossier contient les fichiers de configuration locaux du projet.

## `wol_machines.json`

Liste des machines que HomeHub pourra demarrer avec Wake on LAN.

Exemple :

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

Champs :

- `name` : nom court utilise dans Discord, par exemple `pc-romain`.
- `mac_address` : adresse MAC de la carte reseau du PC.
- `broadcast_address` : adresse broadcast du reseau local, souvent `192.168.1.255`.
- `port` : port Wake on LAN, generalement `9`.
- `enabled` : `true` quand la machine est prete.
- `allowed_discord_user_ids` : utilisateurs Discord autorises a demarrer cette machine.

Tant que `enabled` vaut `false`, la machine ne devra pas etre demarree par le bot.

## Commande Discord

Quand la machine est configuree et activee :

```text
!wol pc-romain
```

La commande doit etre envoyee dans le salon configure par :

```env
DISCORD_CHANNEL_WOL_ID=
```

## `cameras.json`

Liste des cameras visibles dans l'interface web.

Exemple :

```json
{
  "id": "entree",
  "name": "Entree",
  "enabled": true,
  "location": "Maison",
  "snapshot_url": "http://192.168.1.50/snapshot.jpg",
  "stream_url": "http://192.168.1.50/"
}
```

Champs :

- `id` : identifiant technique unique.
- `name` : nom affiche dans l'interface.
- `enabled` : `true` pour afficher la camera.
- `location` : emplacement optionnel.
- `snapshot_url` : URL d'image ou snapshot.
- `stream_url` : URL de flux ou page camera.

Important : ne pas exposer directement les cameras sur Internet. L'acces distant devra passer par VPN/Tailscale ou par une integration securisee.
