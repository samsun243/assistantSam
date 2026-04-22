import asyncio
import os
import sys

# Ajout du chemin pour les imports
sys.path.append(os.getcwd())
from src.data.deriv_data_manager import DerivDataManager
from src.utils.logger import Logger

async def test_get_candles():
    data_manager = DerivDataManager()
    Logger.info("🧪 TEST RÉCUPÉRATION BOUGIES sur Deriv...")
    
    try:
        # Connexion
        await data_manager.connect()
        # Récupération
        symbol = "frxEURUSD"
        df = await data_manager.get_historical_data(symbol, "5m", 10)
        if df is not None and not df.empty:
            Logger.success(f"✅ Données reçues pour {symbol} :")
            print(df.tail())
        else:
            Logger.error("❌ Aucune donnée reçue.")
    except Exception as e:
        Logger.error(f"💥 ERREUR : {e}")
    finally:
        await data_manager.disconnect()

if __name__ == "__main__":
    asyncio.run(test_get_candles())
