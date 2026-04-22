import asyncio
import os
import sys

# Ajout du chemin pour les imports
sys.path.append(os.getcwd())
from src.execution.deriv_executor import DerivExecutor
from src.utils.logger import Logger

async def test_live_trade():
    executor = DerivExecutor()
    Logger.info("🧪 TEST DE TRADE LIVE (Demo) sur Deriv...")
    
    # On tente un achat de 10$ sur EURUSD (Multiplicateurs)
    symbol = "frxEURUSD"
    amount = 10
    
    try:
        # Connexion
        await executor.connect()
        # Exécution (Achat x100)
        success = await executor.execute_multiplier_order(symbol, "buy", amount)
        if success:
            Logger.success(f"🚀 TEST RÉUSSI : Ordre placé avec succès sur {symbol}!")
        else:
            Logger.error("❌ ÉCHEC DU TEST : Impossible de placer l'ordre.")
    except Exception as e:
        Logger.error(f"💥 ERREUR CRITIQUE : {e}")
    finally:
        await executor.disconnect()

if __name__ == "__main__":
    asyncio.run(test_live_trade())
