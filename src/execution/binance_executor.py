import ccxt
from src.utils.logger import Logger
from src.utils.config import Config

class OrderResult:
    def __init__(self, success: bool, price: float = 0.0, order_id: str = ""):
        self.success = success
        self.price = price
        self.order_id = order_id

class BinanceExecutor:
    def __init__(self):
        self.exchange = ccxt.binance({
            'apiKey': Config.BINANCE_API_KEY,
            'secret': Config.BINANCE_API_SECRET,
            'enableRateLimit': True,
        })
        if Config.USE_TESTNET:
            self.exchange.set_sandbox_mode(True)
            
    def execute_order(self, symbol: str, order_type: str, volume: float, sl: float = None, tp: float = None) -> OrderResult:
        """Exécute un ordre Market sur Binance avec protection SL/TP optionnelle"""
        try:
            side = 'buy' if order_type.lower() == 'buy' else 'sell'
            Logger.info(f"🚀 [Binance] Ordre {side.upper()} {volume} sur {symbol}")
            
            # 1. Exécution de l'ordre au marché
            order = self.exchange.create_market_order(symbol, side, volume)
            
            if order and 'id' in order:
                entry_price = order.get('average', order.get('price', 0.0))
                Logger.success(f"✅ Ordre exécuté : ID {order['id']} à {entry_price}")
                
                # 2. Placement de la protection (OCO) si spécifiée
                if sl and tp and side == 'buy':
                    try:
                        Logger.info(f"🛡️ Placement protection OCO : SL={sl}, TP={tp}")
                        # Sur Binance Spot, on utilise la méthode spécifique pour l'OCO
                        # Note: volume doit être le même que l'achat
                        self.exchange.private_post_order_oco({
                            'symbol': symbol.replace('/', ''),
                            'side': 'SELL',
                            'quantity': self.exchange.amount_to_precision(symbol, volume),
                            'price': self.exchange.price_to_precision(symbol, tp),
                            'stopPrice': self.exchange.price_to_precision(symbol, sl),
                            'stopLimitPrice': self.exchange.price_to_precision(symbol, sl), # On met le même pour simplifier
                        })
                        Logger.success("🔒 Protection OCO activée avec succès.")
                    except Exception as e_oco:
                        Logger.error(f"⚠️ Erreur lors du placement de l'OCO : {e_oco}")
                
                return OrderResult(True, entry_price, order['id'])
                
            return OrderResult(False)
            
        except Exception as e:
            Logger.error(f"❌ Erreur exécution Binance : {e}")
            return OrderResult(False)
