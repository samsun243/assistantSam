import asyncio
import aiohttp
import json
import websockets
import os
from dotenv import load_dotenv

load_dotenv()

async def test_new_flow():
    token = os.getenv("DERIV_TOKEN")
    app_id = os.getenv("DERIV_APP_ID")
    acc_id = os.getenv("DERIV_ACCOUNT_ID")
    
    # 1. Obtenir l'OTP via REST
    otp_url = f"https://api.derivws.com/trading/v1/options/accounts/{acc_id}/otp"
    headers = {
        "Authorization": f"Bearer {token}",
        "Deriv-App-ID": str(app_id)
    }
    
    print(f"Requesting OTP for {acc_id}...")
    async with aiohttp.ClientSession() as session:
        async with session.post(otp_url, headers=headers) as resp:
            if resp.status != 200:
                print(f"❌ REST Error {resp.status}: {await resp.text()}")
                return
            data = await resp.json()
            ws_url = data.get("ws_url")
            print(f"✅ OTP Received! WS URL: {ws_url[:50]}...")

    # 2. Se connecter au nouveau WebSocket
    print("Connecting to new WebSocket...")
    async with websockets.connect(ws_url) as ws:
        # On demande le solde
        req = {"balance": 1, "subscribe": 0}
        await ws.send(json.dumps(req))
        resp = await ws.recv()
        print(f"✅ Response: {resp}")

if __name__ == "__main__":
    asyncio.run(test_new_flow())
