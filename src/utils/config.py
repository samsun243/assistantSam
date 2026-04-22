import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    # Binance
    BINANCE_API_KEY = os.getenv("BINANCE_API_KEY")
    BINANCE_API_SECRET = os.getenv("BINANCE_API_SECRET")
    USE_TESTNET = os.getenv("USE_TESTNET", "true").lower() == "true"
    
    # Webhook Server
    WEBHOOK_HOST = os.getenv("WEBHOOK_HOST", "0.0.0.0")
    WEBHOOK_PORT = int(os.getenv("WEBHOOK_PORT", 8000))
    WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "default_secret")
    
    # Telegram
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
    
    # Discord
    DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
    
    # OMEGA Level (LLM)
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    # OANDA Forex
    OANDA_API_KEY = os.getenv("OANDA_API_KEY")
    OANDA_ACCOUNT_ID = os.getenv("OANDA_ACCOUNT_ID")
    
    # Deriv Forex (Native Linux)
    DERIV_TOKEN = os.getenv("DERIV_TOKEN", "YOUR_DERIV_TOKEN")
    DERIV_APP_ID = os.getenv("DERIV_APP_ID", "1089")
    DERIV_ACCOUNT_ID = os.getenv("DERIV_ACCOUNT_ID", "DOT90385617")
    
    @classmethod
    def validate_binance(cls):
        if not cls.BINANCE_API_KEY or not cls.BINANCE_API_SECRET:
            print("⚠️ BINANCE_API_KEY or API_SECRET not found in .env.")
            return False
        return True
