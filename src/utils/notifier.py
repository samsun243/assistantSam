import requests
from src.utils.config import Config
from src.utils.logger import Logger

class TelegramNotifier:
    def __init__(self):
        self.config = Config()
        self.token = self.config.TELEGRAM_BOT_TOKEN
        self.chat_id = self.config.TELEGRAM_CHAT_ID
        self.enabled = bool(self.token and self.chat_id and self.token != "your_bot_token")

    def send_message(self, message):
        """Envoie un message via l'API Telegram."""
        if not self.enabled:
            Logger.warning("Telegram Notifier non configuré. Message ignoré.")
            return False

        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "Markdown"
        }

        try:
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                Logger.success("Notification Telegram envoyée")
                return True
            else:
                Logger.error(f"Erreur Telegram: {response.text}")
                return False
        except Exception as e:
            Logger.error(f"Échec de l'envoi Telegram: {e}")
            return False

    def notify_trade(self, symbol, action, volume, price, status="EXÉCUTÉ"):
        """Notification spécifique pour un trade."""
        emoji = "🚀" if action.lower() == "buy" else "📉"
        msg = (
            f"{emoji} *ORDRE {action.upper()} {status}*\n"
            f"--------------------------\n"
            f"*Symbole:* `{symbol}`\n"
            f"*Volume:* `{volume}`\n"
            f"*Prix:* `{price}`\n"
        )
        return self.send_message(msg)

    def notify_error(self, error_msg):
        """Notification pour les erreurs système."""
        msg = f"⚠️ *ERREUR SYSTÈME*\n--------------------------\n`{error_msg}`"
        return self.send_message(msg)
