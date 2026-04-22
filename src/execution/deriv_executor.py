import asyncio
import aiohttp
import json
import websockets
from src.utils.logger import Logger
from src.utils.config import Config

class DerivExecutor:
    def __init__(self):
        self.api_token = Config.DERIV_TOKEN
        self.app_id = Config.DERIV_APP_ID
        self.account_id = Config.DERIV_ACCOUNT_ID
        self.ws = None
        self.base_rest_url = "https://api.derivws.com/trading/v1/options"

    async def get_otp(self):
        """Récupère un OTP via l'API REST."""
        url = f"{self.base_rest_url}/accounts/{self.account_id}/otp"
        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Deriv-App-ID": str(self.app_id)
        }
        try:
            async with aiohttp.ClientSession(skip_auto_headers={'Content-Type'}) as session:
                async with session.post(url, headers=headers, data="{}") as response:
                    if response.status == 200:
                        data = await response.json(content_type=None)
                        return data.get("data", {}).get("url")
                    else:
                        Logger.error(f"❌ Erreur OTP Executor ({response.status})")
                        return None
        except Exception as e:
            Logger.error(f"💥 Erreur OTP Executor : {e}")
            return None

    async def connect(self):
        if self.ws and self.ws.open:
            return self.ws
        ws_url = await self.get_otp()
        if not ws_url:
            return None
        try:
            self.ws = await websockets.connect(ws_url)
            return self.ws
        except Exception as e:
            Logger.error(f"❌ Échec connexion WebSocket Executor : {e}")
            return None

    async def execute_multiplier_order(self, symbol, order_type, amount):
        """
        Exécute un ordre Rise/Fall sur Deriv v1 (Adapté pour compatibilité).
        Note: On garde le nom de méthode pour la compatibilité avec main.py
        """
        ws = await self.connect()
        if not ws:
            return False

        # Mapping CALL/PUT pour Rise/Fall
        contract_type = "CALL" if order_type.lower() == "buy" else "PUT"

        try:
            # 1. Proposition (Structure simplifiée v1)
            proposal_req = {
                "proposal": 1,
                "amount": amount,
                "basis": "stake",
                "contract_type": contract_type,
                "currency": "USD",
                "duration": 5,
                "duration_unit": "m",
                "symbol": symbol
            }
            
            await ws.send(json.dumps(proposal_req))
            resp1 = json.loads(await asyncio.wait_for(ws.recv(), timeout=10.0))
            
            if 'error' in resp1:
                Logger.error(f"❌ Erreur proposition Rise/Fall : {json.dumps(resp1['error'])}")
                return False
                
            proposal_id = resp1['proposal']['id']
            
            # 2. Achat
            buy_req = {
                "buy": proposal_id,
                "price": amount
            }
            
            await ws.send(json.dumps(buy_req))
            resp2 = json.loads(await asyncio.wait_for(ws.recv(), timeout=10.0))
            
            if 'error' in resp2:
                Logger.error(f"❌ Échec achat Rise/Fall : {resp2['error']['message']}")
                return False
                
            contract_id = resp2['buy']['contract_id']
            Logger.success(f"🔥 Ordre Deriv {contract_type} exécuté ! ID: {contract_id}")
            return True
            
        except Exception as e:
            Logger.error(f"💥 Erreur fatale exécution Deriv v1 : {e}")
            return False

    async def disconnect(self):
        if self.ws:
            await self.ws.close()
            self.ws = None
