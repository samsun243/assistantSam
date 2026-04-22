import ccxt
import pandas as pd
from src.utils.config import Config

class DataManager:
    def __init__(self, exchange_id='binance'):
        self.config = Config()
        exchange_class = getattr(ccxt, exchange_id)
        
        self.exchange = exchange_class({
            'apiKey': self.config.BINANCE_API_KEY,
            'secret': self.config.BINANCE_API_SECRET,
            'enableRateLimit': True,
            'options': {
                'defaultType': 'spot' # can be 'future' if needed
            }
        })
        
        if self.config.USE_TESTNET:
            self.exchange.set_sandbox_mode(True)
            print(f"🔹 Using {exchange_id} Sandbox/Testnet")

    def fetch_ohlcv(self, symbol='BTC/USDT', timeframe='1h', limit=100):
        """
        Fetch historical candle data (OHLCV).
        """
        try:
            print(f"📊 Fetching {limit} candles for {symbol} ({timeframe})...")
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            
            return df
        except Exception as e:
            print(f"❌ Error fetching data: {e}")
            return None

    def get_ticker(self, symbol='BTC/USDT'):
        """
        Get latest price information.
        """
        try:
            return self.exchange.fetch_ticker(symbol)
        except Exception as e:
            print(f"❌ Error fetching ticker: {e}")
            return None
