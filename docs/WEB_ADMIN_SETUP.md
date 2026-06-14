# Administration utilisateurs

La page admin est disponible ici :

```text
/web/admin
```

Elle est visible seulement pour les utilisateurs avec :

```text
role = admin
```

## Fonctions disponibles

- lister les utilisateurs ;
- creer un utilisateur ;
- choisir le role `user` ou `admin` ;
- activer ou desactiver l'acces cameras ;
- activer ou desactiver un compte ;
- supprimer un utilisateur ;
- changer le mot de passe d'un utilisateur ;
- reinitialiser l'OTP d'un utilisateur ;
- afficher le secret OTP du nouvel utilisateur au moment de la creation.

## Creation utilisateur

Lors de la creation, l'interface affiche :

```text
Secret OTP
URI OTP
```

Le secret doit etre ajoute dans l'application OTP de l'utilisateur.

Important : le secret OTP est affiche a la creation. Il ne faut pas le partager dans un endroit public.

## Protection

Un admin ne peut pas se retirer lui-meme le role admin ni desactiver son propre compte depuis cette page.

Un admin ne peut pas supprimer son propre compte depuis cette page.

La suppression d'un utilisateur supprime le compte, mais ne supprime pas automatiquement son dossier fichiers.

Si l'admin perd son mot de passe et son OTP, voir :

```text
docs/ADMIN_RECOVERY.md
```
