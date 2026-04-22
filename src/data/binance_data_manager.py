import ccxt
import pandas as pd
from src.utils.logger import Logger
from src.utils.config import Config

class BinanceDataManager:
    def __init__(self):
        self.exchange = ccxt.binance({
            'apiKey': Config.BINANCE_API_KEY,
            'secret': Config.BINANCE_API_SECRET,
            'enableRateLimit': True,
        })
        if Config.USE_TESTNET:
            self.exchange.set_sandbox_mode(True)
            
    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> pd.DataFrame:
        """Récupère l'historique OHLCV d'un symbole sur Binance"""
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=['time', 'open', 'high', 'low', 'close', 'tick_volume'])
            df['time'] = pd.to_datetime(df['time'], unit='ms')
            return df
        except Exception as e:
            Logger.error(f"Erreur de récupération des données Binance pour {symbol}: {e}")
            return None
