# Acces externe sans VPN

Decision retenue :

```text
Cloudflare Tunnel
-> HomeHub login + OTP
```

Objectif :

- pas de VPN a installer sur les telephones ;
- pas de port ouvert sur la box ;
- une seule authentification utilisateur cote HomeHub ;
- acces via une URL du type `https://homehub.ton-domaine.fr`.

## Pourquoi Cloudflare Tunnel

Le Raspberry initie une connexion sortante vers Cloudflare avec `cloudflared`.

Donc :

- pas besoin d'ouvrir le port 8000 ;
- pas besoin de redirection NAT ;
- HomeHub n'est pas directement expose par l'IP publique de la maison.

## Securite cote HomeHub

Avant exposition externe, HomeHub inclut :

- login + mot de passe ;
- OTP obligatoire ;
- rate limit login/OTP ;
- cookies `HttpOnly` ;
- option cookie `Secure` pour HTTPS ;
- headers securite ;
- logs API ;
- notification Discord sur connexion reussie.

## Variables recommandees sur Raspberry

Quand HomeHub sera derriere HTTPS via Cloudflare :

```env
WEB_COOKIE_SECURE=true
AUTH_MAX_ATTEMPTS=5
AUTH_LOCKOUT_MINUTES=10
```

En developpement local Windows, garder :

```env
WEB_COOKIE_SECURE=false
```

Sinon le navigateur peut refuser le cookie en HTTP local.

## Flux utilisateur

```text
https://homehub.ton-domaine.fr
-> login HomeHub
-> OTP HomeHub
-> accueil
```

## A faire sur Raspberry plus tard

1. Creer un domaine ou sous-domaine dans Cloudflare.
2. Installer `cloudflared` sur le Raspberry.
3. Creer un tunnel.
4. Router `homehub.ton-domaine.fr` vers `http://127.0.0.1:8000`.
5. Verifier que l'API n'est pas exposee directement sur la box.
6. Activer `WEB_COOKIE_SECURE=true`.
