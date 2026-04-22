from src.utils.logger import Logger

class Executor:
    def __init__(self, exchange):
        self.exchange = exchange

    def place_order(self, symbol, side, amount, order_type='market', price=None):
        """
        Place an order on the exchange.
        """
        try:
            Logger.info(f"📝 Placing {side} {order_type} order for {amount} {symbol}...")
            
            if order_type == 'market':
                order = self.exchange.create_order(symbol, order_type, side, amount)
            else:
                order = self.exchange.create_order(symbol, order_type, side, amount, price)
                
            Logger.success(f"Order placed successfully: ID {order['id']}")
            return order
        except Exception as e:
            Logger.error(f"Failed to place order: {e}")
            return None

    def get_balance(self, currency='USDT'):
        """
        Get the balance of a specific currency.
        """
        try:
            balance = self.exchange.fetch_balance()
            return balance['total'].get(currency, 0.0)
        except Exception as e:
            Logger.error(f"Failed to fetch balance: {e}")
            return 0.0
