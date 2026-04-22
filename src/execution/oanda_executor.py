import oandapyV20
import oandapyV20.endpoints.orders as orders
from src.utils.logger import Logger
from src.utils.config import Config

class OandaExecutor:
    def __init__(self):
        self.api_key = Config.OANDA_API_KEY
        self.account_id = Config.OANDA_ACCOUNT_ID
        self.client = oandapyV20.API(access_token=self.api_key, environment="practice")

    def execute_order(self, symbol, order_type, units):
        """Exécute un ordre Market sur OANDA."""
        # Pour OANDA, buy = positif, sell = négatif
        side_units = int(units) if order_type.lower() == 'buy' else -int(units)
        
        data = {
            "order": {
                "units": str(side_units),
                "instrument": symbol,
                "timeInForce": "FOK",
                "type": "MARKET",
                "positionFill": "DEFAULT"
            }
        }
        
        try:
            Logger.info(f"Création d'un ordre {order_type.upper()} {units} sur {symbol} via OANDA")
            r = orders.OrderCreate(accountID=self.account_id, data=data)
            self.client.request(r)
            
            result = r.response
            if 'orderFillTransaction' in result:
                price = float(result['orderFillTransaction']['price'])
                Logger.success(f"Ordre OANDA exécuté : ID {result['orderFillTransaction']['id']} @ {price}")
                return True
            
            Logger.error(f"Échec de l'ordre OANDA : {result}")
            return False
            
        except Exception as e:
            Logger.error(f"Erreur OandaExecutor sur {symbol} : {e}")
            return False
