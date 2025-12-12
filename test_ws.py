import asyncio
import websockets
import json

# --- CONFIGURATION ---
# 1. Start server (uvicorn main:app --reload)
# 2. Create graph via POST /graph/create
# 3. Paste the resulting ID here:
GRAPH_ID = "3bb7d4d6-e18c-4c44-97ac-15ca8dd2f193" 

async def stream_workflow():
    uri = f"ws://localhost:8000/ws/graph/run/{GRAPH_ID}"
    print(f"Connecting to: {uri}")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("Connected! Sending initial state...")

            # 1. Send Initial State
            payload = {
                "initial_state": {
                    "code": "def hello():\n    print('test')\n    for i in range(10): pass",
                    "quality_score": 0
                }
            }
            await websocket.send(json.dumps(payload))
            print("State sent. Listening for stream...\n" + "-"*30)

            # 2. Listen loop
            while True:
                try:
                    message = await websocket.recv()
                    print(f"[STREAM] {message}")
                    if "final_state" in message:
                        break
                except websockets.exceptions.ConnectionClosed:
                    print("-" * 30)
                    print("Connection closed by server.")
                    break
                    
    except Exception as e:
        print(f"Connection Failed: {e}")
        print("Ensure server is running and GRAPH_ID is correct.")

if __name__ == "__main__":
    asyncio.run(stream_workflow())