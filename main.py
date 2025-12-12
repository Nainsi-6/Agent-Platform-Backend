import uuid
import asyncio
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from typing import Dict

from app.engine import WorkflowEngine
from app.registry import NODE_REGISTRY, ROUTER_REGISTRY
from app.schemas import CreateGraphRequest, RunRequest, RunResponse

app = FastAPI(title="AI Agent Backend Assignment")

# --- In-Memory Stores ---
# GRAPH_STORE: Holds the structure (nodes/edges)
# RUN_STORE: Holds the results (final state/logs)
GRAPH_STORE: Dict[str, WorkflowEngine] = {}
RUN_STORE: Dict[str, Dict] = {}

# --- 1. POST /graph/create (Compliance: Dynamic Graph Building) ---
@app.post("/graph/create")
def create_graph(payload: CreateGraphRequest):
    graph = WorkflowEngine()
    
    # 1. Add Nodes
    for node_def in payload.nodes:
        if node_def.function not in NODE_REGISTRY:
            raise HTTPException(400, f"Function '{node_def.function}' not found in registry.")
        graph.add_node(node_def.name, NODE_REGISTRY[node_def.function])
    
    # 2. Set Entry Point
    graph.set_entry_point(payload.entry_point)
    
    # 3. Add Edges
    for edge in payload.edges:
        if edge.router:
            # Conditional Edge (Branching)
            if edge.router not in ROUTER_REGISTRY:
                raise HTTPException(400, f"Router '{edge.router}' not found.")
            graph.add_conditional_edge(edge.source, ROUTER_REGISTRY[edge.router])
        elif edge.target:
            # Standard Edge
            graph.add_edge(edge.source, edge.target)
        else:
            raise HTTPException(400, "Edge must have either 'target' or 'router'.")

    graph_id = str(uuid.uuid4())
    GRAPH_STORE[graph_id] = graph
    return {"graph_id": graph_id, "message": "Graph created successfully."}

# --- 2. POST /graph/run (Compliance: Run by ID) ---
@app.post("/graph/run", response_model=RunResponse)
async def run_graph(payload: RunRequest):
    if payload.graph_id not in GRAPH_STORE:
        raise HTTPException(404, "Graph ID not found.")
    
    engine = GRAPH_STORE[payload.graph_id]
    
    # Run
    try:
        run_id, final_state, logs = await engine.run(payload.initial_state)
        
        # Save State (So GET /state works)
        RUN_STORE[run_id] = {"state": final_state, "logs": logs}
        
        return RunResponse(run_id=run_id, final_state=final_state, execution_log=logs)
    except Exception as e:
        raise HTTPException(500, f"Execution failed: {str(e)}")

# --- 3. GET /graph/state/{run_id} (Compliance: Check State) ---
@app.get("/graph/state/{run_id}")
def get_state(run_id: str):
    # Debugging helper (optional, prints to terminal)
    print(f"DEBUG Check: Looking for {run_id} in {list(RUN_STORE.keys())}")
    
    if run_id not in RUN_STORE:
        raise HTTPException(404, "Run ID not found.")
    return RUN_STORE[run_id]

# --- 4. WebSocket Endpoint (Add-on: Real-time Streaming) ---
@app.websocket("/ws/graph/run/{graph_id}")
async def websocket_run(websocket: WebSocket, graph_id: str):
    """
    Connect via WebSocket to run a graph and stream logs in real-time.
    Send JSON initial_state after connecting.
    """
    await websocket.accept()
    
    if graph_id not in GRAPH_STORE:
        await websocket.send_text("Error: Graph ID not found")
        await websocket.close()
        return

    engine = GRAPH_STORE[graph_id]

    try:
        # Expect initial state from client
        data = await websocket.receive_json()
        initial_state = data.get("initial_state", {})
        
        # Callback to stream logs to WS
        async def stream_log(msg: str):
            await websocket.send_text(msg)
        
        # Execute the run
        # NOTE: We capture the returned run_id and results
        run_id, final_state, final_logs = await engine.run(initial_state, log_callback=stream_log)
        
        # --- CRITICAL FIX: Save the result to RUN_STORE ---
        RUN_STORE[run_id] = {"state": final_state, "logs": final_logs}
        # -------------------------------------------------
        
        # Send final result to client
        await websocket.send_json({
            "status": "complete", 
            "run_id": run_id, 
            "final_state": final_state
        })
        await websocket.close()

    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        await websocket.send_text(f"Error: {str(e)}")
        await websocket.close()