import oandapyV20
import oandapyV20.endpoints.instruments as instruments
import pandas as pd
from src.utils.logger import Logger
from src.utils.config import Config

class OandaDataManager:
    def __init__(self):
        self.api_key = Config.OANDA_API_KEY
        self.account_id = Config.OANDA_ACCOUNT_ID
        self.client = oandapyV20.API(access_token=self.api_key, environment="practice")

    def get_historical_data(self, symbol, timeframe_str, count=100):
        """Récupère les bougies depuis OANDA API v20."""
        # Mapping des timeframes (ex: 5m -> M5)
        tf_map = {
            "1m": "M1",
            "5m": "M5",
            "15m": "M15",
            "1h": "H1",
            "4h": "H4",
            "1d": "D"
        }
        granularity = tf_map.get(timeframe_str, "M5")
        
        params = {
            "count": count,
            "granularity": granularity
        }
        
        try:
            r = instruments.InstrumentsCandles(instrument=symbol, params=params)
            self.client.request(r)
            
            candles = r.response.get('candles', [])
            if not candles:
                return None
                
            data = []
            for candle in candles:
                if candle['complete']:
                    data.append({
                        'time': candle['time'],
                        'open': float(candle['mid']['o']),
                        'high': float(candle['mid']['h']),
                        'low': float(candle['mid']['l']),
                        'close': float(candle['mid']['c']),
                        'volume': int(candle['volume'])
                    })
            
            df = pd.DataFrame(data)
            df['time'] = pd.to_datetime(df['time'])
            df.set_index('time', inplace=True)
            return df
            
        except Exception as e:
            Logger.error(f"Erreur OandaDataManager sur {symbol} : {e}")
            return None
