import asyncio
import websockets
import json
import os
from dotenv import load_dotenv

load_dotenv()

async def test_auth():
    token = os.getenv("DERIV_TOKEN")
    app_id = os.getenv("DERIV_APP_ID", "1089")
    
    url = f"wss://ws.derivws.com/websockets/v3?app_id={app_id}"
    print(f"Connecting to {url}...")
    
    async with websockets.connect(url) as websocket:
        auth_req = {"authorize": token}
        await websocket.send(json.dumps(auth_req))
        
        response = await websocket.recv()
        data = json.loads(response)
        if "error" in data:
             print(f"❌ Error: {data['error']['message']}")
        else:
             print(f"✅ Success! Welcome {data['authorize']['fullname']}")

if __name__ == "__main__":
    asyncio.run(test_auth())
