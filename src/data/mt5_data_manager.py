import pandas as pd
from mt5linux import MetaTrader5
from src.utils.logger import Logger
from src.utils.config import Config
import time

class MT5DataManager:
    def __init__(self):
        self.mt5 = MetaTrader5()
        self.initialized = False

    def connect(self):
        if not self.mt5.initialize():
            Logger.error(f"MT5 DataManager : Échec connexion au pont RPYC. {self.mt5.last_error()}")
            return False
        self.initialized = True
        return True

    def get_historical_data(self, symbol, timeframe_str, count=100):
        """Récupère les bougies depuis MT5 (via Wine)."""
        if not self.initialized and not self.connect():
            return None

        # Mapping des timeframes (ex: 5m -> TIMEFRAME_M5)
        tf_map = {
            "1m": self.mt5.TIMEFRAME_M1,
            "5m": self.mt5.TIMEFRAME_M5,
            "15m": self.mt5.TIMEFRAME_M15,
            "1h": self.mt5.TIMEFRAME_H1,
            "4h": self.mt5.TIMEFRAME_H4,
            "1d": self.mt5.TIMEFRAME_D1
        }
        
        tf = tf_map.get(timeframe_str, self.mt5.TIMEFRAME_M5)
        
        rates = self.mt5.copy_rates_from_pos(symbol, tf, 0, count)
        
        if rates is None or len(rates) == 0:
            Logger.error(f"Impossible de récupérer les données pour {symbol}")
            return None
            
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.set_index('time', inplace=True)
        
        # On renome pour compatibilité avec StrategyEngine
        df.rename(columns={'tick_volume': 'volume'}, inplace=True)
        
        return df

    def get_symbols_list(self):
        """Récupère la liste des symboles Forex disponibles."""
        if not self.initialized and not self.connect():
            return []
        
        symbols = self.mt5.symbols_get()
        return [s.name for s in symbols] if symbols else []
