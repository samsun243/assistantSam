import random
import time
from src.utils.logger import Logger

class WhaleTracker:
    def __init__(self, target_assets=['BTC', 'ETH']):
        self.target_assets = target_assets
        self.anomaly_threshold_usd = 10_000_000 # Alert on >10M$ transfers
        Logger.info("O.M.E.G.A: Whale Tracker & Mempool Scanner initialisés.")

    def scan_mempool(self, asset):
        """
        Simule l'écoute du Mempool pour détecter des transactions hors normes.
        Dans un système réel, on utiliserait un nœud WebSocket Web3/Alchemy.
        """
        # Générer un faux flux de données pour la démonstration
        activity_score = random.uniform(0.1, 10.0)
        
        if activity_score > 9.0:
            transaction_size = random.uniform(15, 100) * 1_000_000
            if transaction_size > self.anomaly_threshold_usd:
                direction = "EXCHANGE_INFLOW" if random.random() > 0.5 else "EXCHANGE_OUTFLOW"
                Logger.warning(f"🚨 ALERTE WHALE 🚨 Transfert massif {asset} détécté: ${transaction_size/1e6:.1f}M ({direction})")
                
                # Inflow = Potentielle pression vendeuse
                # Outflow = Potentielle pression acheteuse
                return "BEARISH_SHOCK" if direction == "EXCHANGE_INFLOW" else "BULLISH_SHOCK"
                
        return "NORMAL"

    def analyze_order_book_imbalance(self, order_book):
        """
        Calcule l'Order Book Imbalance (Différence entre Bids et Asks)
        pour anticiper les mouvements High-Frequency.
        """
        if not order_book or 'bids' not in order_book or 'asks' not in order_book:
            return 0.0

        bids = sum(vol for price, vol in order_book['bids'][:20])
        asks = sum(vol for price, vol in order_book['asks'][:20])
        
        total = bids + asks
        if total == 0:
            return 0.0
            
        imbalance = (bids - asks) / total
        Logger.info(f"Microstructure: Imbalance Carnet d'ordres = {imbalance:.2f} (Bids: {bids:.1f}, Asks: {asks:.1f})")
        return imbalance
