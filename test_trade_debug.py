import asyncio
import os
import sys

# Ajout du chemin pour les imports
sys.path.append(os.getcwd())
from src.execution.deriv_executor import DerivExecutor
from src.utils.logger import Logger

async def test_live_trade():
    executor = DerivExecutor()
    Logger.info("🧪 TEST DE TRADE LIVE (Debug) sur Deriv...")
    
    try:
        Logger.info("1. Tentative de connexion...")
        api = await executor.connect()
        if not api:
            Logger.error("❌ Échec de connexion/auth.")
            return

        Logger.info("2. Signature de proposition (EURUSD)...")
        symbol = "frxEURUSD"
        amount = 10
        proposal_req = {
            "proposal": 1,
            "amount": amount,
            "basis": "stake",
            "contract_type": "MULTUP",
            "currency": "USD",
            "symbol": symbol,
            "multiplier": 100
        }
        
        proposal = await api.proposal(proposal_req)
        Logger.info(f"3. Réponse proposition: {proposal}")
        
        if 'error' in proposal:
            Logger.error(f"❌ Erreur proposée: {proposal['error']['message']}")
            return

        proposal_id = proposal['proposal']['id']
        Logger.info(f"4. Achat du contrat {proposal_id}...")
        
        buy_req = {"buy": proposal_id, "price": amount}
        result = await api.buy(buy_req)
        Logger.info(f"5. Résultat achat: {result}")
        
        if 'error' in result:
            Logger.error(f"❌ Échec achat: {result['error']['message']}")
        else:
            Logger.success(f"🚀 TEST RÉUSSI : Ordre de {amount}$ placé !")
            
    except Exception as e:
        Logger.error(f"💥 ERREUR : {e}")
    finally:
        await executor.disconnect()

if __name__ == "__main__":
    asyncio.run(test_live_trade())
