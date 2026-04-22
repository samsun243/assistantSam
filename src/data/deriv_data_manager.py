import asyncio
import pandas as pd
import aiohttp
import json
import websockets
from src.utils.logger import Logger
from src.utils.config import Config

class DerivDataManager:
    def __init__(self):
        self.api_token = Config.DERIV_TOKEN
        self.app_id = Config.DERIV_APP_ID
        self.account_id = Config.DERIV_ACCOUNT_ID
        self.ws = None
        self.base_rest_url = "https://api.derivws.com/trading/v1/options"
        self.req_id_counter = 0

    async def get_otp(self):
        """Récupère un OTP via l'API REST de Deriv."""
        url = f"{self.base_rest_url}/accounts/{self.account_id}/otp"
        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Deriv-App-ID": str(self.app_id)
        }
        
        try:
            # On utilise skip_auto_headers pour empêcher aiohttp d'ajouter un Content-Type qui fâche le serveur
            async with aiohttp.ClientSession(skip_auto_headers={'Content-Type'}) as session:
                # Force l'envoi de {} brut sans aucun header de type
                async with session.post(url, headers=headers, data="{}") as response:
                    if response.status == 200:
                        # On force le décodage même si le mimetype est text/plain
                        data = await response.json(content_type=None)
                        # Correction du parsing : le serveur renvoie {"data": {"url": "..."}}
                        return data.get("data", {}).get("url")
                    else:
                        error_text = await response.text()
                        Logger.error(f"❌ Erreur OTP REST ({response.status}): {error_text}")
                        return None
        except Exception as e:
            Logger.error(f"💥 Erreur lors de la récupération de l'OTP : {e}")
            return None

    async def connect(self):
        """Initialise la connexion WebSocket v1 avec OTP."""
        if self.ws and self.ws.open:
            return self.ws
            
        ws_url = await self.get_otp()
        if not ws_url:
            Logger.error("❌ Impossible d'obtenir l'URL WebSocket authentifiée.")
            return None

        try:
            Logger.info(f"🔌 Connexion au WebSocket v1 (OTP)...")
            self.ws = await websockets.connect(ws_url)
            Logger.success("✅ Connecté au WebSocket Deriv Options v1.")
            return self.ws
        except Exception as e:
            Logger.error(f"❌ Échec de connexion WebSocket v1 : {e}")
            self.ws = None
            return None

    async def get_historical_data(self, symbol, timeframe_str, count=100):
        """Récupère les bougies (OHLC) depuis Deriv v1."""
        ws = await self.connect()
        if not ws:
            return None

        # Mapping des timeframes
        tf_map = {"1m": 60, "5m": 300, "1h": 3600, "1d": 86400}
        granularity = tf_map.get(timeframe_str, 300)

        try:
            self.req_id_counter += 1
            params = {
                "ticks_history": symbol,
                "adjust_start_time": 1,
                "count": int(count),
                "end": "latest",
                "style": "candles",
                "granularity": int(granularity),
                "req_id": self.req_id_counter
            }
            
            await ws.send(json.dumps(params))
            
            # Attente de la réponse
            response_json = await asyncio.wait_for(ws.recv(), timeout=15.0)
            response = json.loads(response_json)
            
            if 'error' in response:
                Logger.error(f"❌ Erreur Deriv API v1 ({symbol}) : {response['error']['message']}")
                return None
                
            if 'candles' not in response:
                Logger.error(f"⚠️ Aucune bougie reçue pour {symbol}.")
                return None

            candles = response['candles']
            df = pd.DataFrame(candles)
            
            # Conversion des types
            df['epoch'] = pd.to_datetime(df['epoch'], unit='s')
            df.set_index('epoch', inplace=True)
            df.index.name = 'time'
            
            for col in ['open', 'high', 'low', 'close']:
                df[col] = df[col].astype(float)
            
            return df
            
        except Exception as e:
            Logger.error(f"💥 Erreur lors de la récupération des prix v1 : {e}")
            return None

    async def disconnect(self):
        if self.ws:
            await self.ws.close()
            self.ws = None
