import json
import logging
from urllib.error import URLError
from urllib.request import Request, urlopen

from app.config import Settings


logger = logging.getLogger(__name__)


def notify_web_login(settings: Settings, username: str, ip_address: str | None) -> None:
    if not settings.discord_token or not settings.discord_channel_login_logs_id:
        return

    url = f"https://discord.com/api/v10/channels/{settings.discord_channel_login_logs_id}/messages"
    payload = {
        "content": (
            "[WEB] Connexion reussie\n"
            f"Utilisateur: {username}\n"
            f"IP: {ip_address or 'inconnue'}"
        )
    }
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bot {settings.discord_token}",
            "Content-Type": "application/json",
            "User-Agent": "HomeHub/1.0",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=5) as response:
            if response.status >= 300:
                logger.warning("Discord login notification failed status=%s", response.status)
    except (OSError, URLError):
        logger.exception("Discord login notification failed")
