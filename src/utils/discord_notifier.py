import requests
import json
from src.utils.config import Config
from src.utils.logger import Logger

class DiscordNotifier:
    def __init__(self):
        self.config = Config()
        self.webhook_url = self.config.DISCORD_WEBHOOK_URL
        self.enabled = bool(self.webhook_url and "/api/webhooks" in self.webhook_url)

    def send_embed(self, title, description, color=0x3498db, fields=None):
        """Envoie un message riche (Embed) sur Discord."""
        if not self.enabled:
            return False

        payload = {
            "embeds": [{
                "title": title,
                "description": description,
                "color": color,
                "fields": fields or [],
                "footer": {"text": "argentIA OMEGA Level"}
            }]
        }

        try:
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            return response.status_code == 204
        except Exception as e:
            Logger.error(f"Erreur Discord: {e}")
            return False

    def notify_trade(self, symbol, action, volume, price, status="EXÉCUTÉ"):
        """Notification de trade stylisée."""
        color = 0x2ecc71 if action.upper() == "BUY" else 0xe74c3c
        emoji = "🚀" if action.upper() == "BUY" else "📉"
        
        fields = [
            {"name": "Symbole", "value": f"`{symbol}`", "inline": True},
            {"name": "Volume", "value": f"`{volume}`", "inline": True},
            {"name": "Prix", "value": f"`{price}`", "inline": True}
        ]
        
        return self.send_embed(
            f"{emoji} ORDRE {action.upper()} {status}",
            f"L'agent a pris une position sur le marché.",
            color=color,
            fields=fields
        )

    def notify_error(self, message):
        """Notification d'erreur."""
        return self.send_embed("⚠️ ERREUR SYSTÈME", f"```{message}```", color=0xff0000)
