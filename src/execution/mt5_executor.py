from mt5linux import MetaTrader5
from src.utils.config import Config
from src.utils.logger import Logger

class MT5Executor:
    def __init__(self):
        self.config = Config()
        self.mt5 = MetaTrader5()
        self.initialized = False

    def connect(self):
        """Initialise la connexion à MT5."""
        if not self.mt5.initialize():
            Logger.error(f"Échec de l'initialisation de MT5 (Executor): {self.mt5.last_error()}")
            return False
        
        authorized = self.mt5.login(
            login=int(self.config.MT5_ACCOUNT),
            password=self.config.MT5_PASSWORD,
            server=self.config.MT5_SERVER
        )
        
        if not authorized:
            Logger.error(f"Échec de la connexion au compte MT5 (Executor): {self.mt5.last_error()}")
            return False
            
        self.initialized = True
        return True

    def execute_order(self, symbol, order_type, volume, stop_loss=None, take_profit=None):
        """Exécute un ordre d'achat ou de vente."""
        if not self.initialized and not self.connect():
            return None

        # Vérifier si le symbole est disponible
        symbol_info = self.mt5.symbol_info(symbol)
        if symbol_info is None:
            Logger.error(f"Symbole {symbol} non trouvé")
            return None

        if not symbol_info.visible:
            if not self.mt5.symbol_select(symbol, True):
                Logger.error(f"Impossible de sélectionner le symbole {symbol}")
                return None

        # Préparer la requête
        point = self.mt5.symbol_info(symbol).point
        price = self.mt5.symbol_info_tick(symbol).ask if order_type == 'buy' else self.mt5.symbol_info_tick(symbol).bid
        
        order_dict = {
            "action": self.mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": float(volume),
            "type": self.mt5.ORDER_TYPE_BUY if order_type == 'buy' else self.mt5.ORDER_TYPE_SELL,
            "price": price,
            "magic": 123456,
            "comment": "argentIA auto trade",
            "type_time": self.mt5.ORDER_TIME_GTC,
            "type_filling": self.mt5.ORDER_FILLING_IOC,
        }

        if stop_loss:
            order_dict["sl"] = stop_loss
        if take_profit:
            order_dict["tp"] = take_profit

        # Envoyer l'ordre
        result = self.mt5.order_send(order_dict)
        
        if result.retcode != self.mt5.TRADE_RETCODE_DONE:
            Logger.error(f"Échec de l'ordre {order_type} sur {symbol}: {result.comment} (code {result.retcode})")
            return None
            
        Logger.success(f"Ordre {order_type} exécuté avec succès sur {symbol} @ {price}")
        return result

    def close_all_positions(self, symbol=None):
        """Ferme toutes les positions ouvertes (ou celles d'un symbole spécifique)."""
        if not self.initialized and not self.connect():
            return

        positions = self.mt5.positions_get(symbol=symbol)
        if positions is None or len(positions) == 0:
            Logger.info("Aucune position à fermer")
            return

        for pos in positions:
            tick = self.mt5.symbol_info_tick(pos.symbol)
            
            # Action de fermeture (ordre inverse)
            type_close = self.mt5.ORDER_TYPE_SELL if pos.type == self.mt5.POSITION_TYPE_BUY else self.mt5.ORDER_TYPE_BUY
            price_close = tick.bid if pos.type == self.mt5.POSITION_TYPE_BUY else tick.ask
            
            request = {
                "action": self.mt5.TRADE_ACTION_DEAL,
                "symbol": pos.symbol,
                "volume": pos.volume,
                "type": type_close,
                "position": pos.ticket,
                "price": price_close,
                "magic": 123456,
                "comment": "argentIA close position",
                "type_time": self.mt5.ORDER_TIME_GTC,
                "type_filling": self.mt5.ORDER_FILLING_IOC,
            }
            
            result = self.mt5.order_send(request)
            if result.retcode != self.mt5.TRADE_RETCODE_DONE:
                Logger.error(f"Échec de la fermeture de la position {pos.ticket}: {result.comment}")
            else:
                Logger.success(f"Position {pos.ticket} fermée avec succès")

    def close(self):
        self.mt5.shutdown()
