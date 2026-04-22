import time
import sys
from pathlib import Path

# Ajouter le chemin pour trouver le Logger d'Omega
sys.path.append(str(Path(__file__).parent.parent))
from src.utils.logger import Logger

def simulate_trade():
    print("🚀 Simulation d'un événement de trading pour Sam...")
    
    # 1. Signal RSI/MACD
    Logger.info("RSI à 28.5 (Survente) détecté sur BTC/USDT.")
    time.sleep(1)
    
    # 2. Exécution d'achat
    Logger.trade("Achat de 0.001 BTC à 64500 USD exécuté avec succès.", "BUY")
    
    print("✅ Simulation terminée. Vérifiez si Sam a réagi !")

if __name__ == "__main__":
    simulate_trade()
