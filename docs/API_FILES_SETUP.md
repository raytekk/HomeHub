# API fichiers HomeHub

L'API fichiers utilise l'utilisateur connecte pour isoler les espaces.

Exemple :

```text
family-files/admin/
family-files/romain/
family-files/user-2/
```

Un utilisateur normal ne peut agir que dans son propre dossier.

## Routes

Toutes les routes demandent :

```text
Authorization: Bearer ACCESS_TOKEN
```

Routes disponibles :

```text
GET    /files
GET    /files/list?path=.
POST   /files/folder
POST   /files/upload
GET    /files/download?path=...
PATCH  /files/rename
DELETE /files/delete
```

## Creer un dossier

```json
{
  "parent_path": ".",
  "folder_name": "Documents"
}
```

## Renommer

```json
{
  "source_path": "Documents",
  "new_name": "Papiers"
}
```

## Supprimer

```json
{
  "path": "Papiers"
}
```

Pour l'instant, un dossier doit etre vide pour etre supprime.

## Securite

L'API refuse les chemins qui sortent du dossier utilisateur, par exemple :

```text
../../autre-user
```

Les noms contenant des caracteres dangereux Windows sont refuses :

```text
\ / : * ? " < > |
```
