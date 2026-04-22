from src.utils.logger import Logger

class RiskManager:
    def __init__(self, risk_per_trade=0.01, max_sl_percent=0.05):
        """
        Gère le risque global du bot.
        :param risk_per_trade: Pourcentage du capital risqué par trade (ex: 0.01 = 1%)
        :param max_sl_percent: Stop Loss maximum autorisé (ex: 0.05 = 5%)
        """
        self.risk_per_trade = risk_per_trade
        self.max_sl_percent = max_sl_percent
        self.consecutive_losses = 0
        self.max_consecutive_losses = 3

    def calculate_position_size(self, capital, entry_price, stop_loss_price):
        """
        Calcule la taille de position en fonction du risque.
        """
        risk_amount = capital * self.risk_per_trade
        price_risk = abs(entry_price - stop_loss_price)
        
        if price_risk == 0:
            return 0
            
        size = risk_amount / price_risk
        return size

    def get_exit_levels(self, side, entry_price, atr):
        """
        Calcule les niveaux de sortie dynamiques basés sur l'ATR.
        """
        # On utilise 1.5 fois l'ATR pour le Stop Loss (volatilité normale)
        # Et un ratio de 2 pour le Take Profit
        sl_distance = atr * 1.5
        tp_distance = sl_distance * 2
        
        # Sécurité : ne jamais dépasser le max_sl_percent
        max_sl_dist = entry_price * self.max_sl_percent
        sl_distance = min(sl_distance, max_sl_dist)

        if side.lower() == 'buy':
            sl = entry_price - sl_distance
            tp = entry_price + tp_distance
        else:
            sl = entry_price + sl_distance
            tp = entry_price - tp_distance
            
        return round(sl, 6), round(tp, 6)

    def check_trading_allowed(self):
        """
        Vérifie si le bot a le droit de trader (protection après pertes).
        """
        if self.consecutive_losses >= self.max_consecutive_losses:
            Logger.warning("🚨 PAUSE DE SÉCURITÉ : Trop de pertes consécutives.")
            return False
        return True

    def record_result(self, profit):
        if profit < 0:
            self.consecutive_losses += 1
        else:
            self.consecutive_losses = 0
