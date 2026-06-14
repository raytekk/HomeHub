# Page cameras

La page cameras est disponible ici :

```text
/web/cameras
```

Elle est visible uniquement pour les utilisateurs avec :

```text
can_access_cameras = true
```

## Configuration

Les cameras sont configurees dans :

```text
config/cameras.json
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

## Etat actuel

La page affiche :

- les cameras activees ;
- un snapshot si `snapshot_url` est renseigne ;
- un bouton de flux si `stream_url` est renseigne ;
- un message placeholder si aucune camera n'est activee.

## Securite

Pour l'instant, les URLs sont affichees telles quelles. Sur le Raspberry, il faudra eviter d'exposer les cameras directement a Internet.

Approche recommandee :

- acces web via Tailscale/VPN ;
- cameras accessibles seulement sur le reseau local ;
- plus tard, proxy securise cote HomeHub si necessaire.
