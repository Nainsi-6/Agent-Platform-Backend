import asyncio
import uuid
from typing import Dict, Any, Callable, Optional

State = Dict[str, Any]

class WorkflowEngine:
    def __init__(self):
        self.nodes: Dict[str, Callable] = {}
        self.edges: Dict[str, str] = {} 
        self.conditional_edges: Dict[str, Callable[[State], str]] = {}
        self.entry_point: str = ""
        self.end_point: str = "END"

    def add_node(self, name: str, func: Callable):
        self.nodes[name] = func

    def set_entry_point(self, name: str):
        self.entry_point = name

    def add_edge(self, source: str, destination: str):
        self.edges[source] = destination

    def add_conditional_edge(self, source: str, router: Callable[[State], str]):
        self.conditional_edges[source] = router

    async def run(self, initial_state: State, log_callback: Optional[Callable[[str], Any]] = None):
        """
        Executes the graph. 
        log_callback: Optional function to stream logs (e.g., to WebSocket)
        """
        current_node_name = self.entry_point
        state = initial_state.copy() # Avoid mutating original input
        logs = []
        run_id = str(uuid.uuid4())

        # Helper to handle logging to both list and WebSocket
        async def log(message: str):
            logs.append(message)
            if log_callback:
                if asyncio.iscoroutinefunction(log_callback):
                    await log_callback(message)
                else:
                    log_callback(message)

        await log(f"Starting Workflow ID: {run_id}")

        while current_node_name != self.end_point:
            await log(f"Executing node: {current_node_name}...")
            
            # 1. Validation
            if current_node_name not in self.nodes:
                error_msg = f"Error: Node '{current_node_name}' not found."
                await log(error_msg)
                raise ValueError(error_msg)
            
            # 2. Execute Node
            node_func = self.nodes[current_node_name]
            if asyncio.iscoroutinefunction(node_func):
                state = await node_func(state)
            else:
                state = node_func(state)

            # 3. Route to Next
            if current_node_name in self.conditional_edges:
                router = self.conditional_edges[current_node_name]
                next_node = router(state)
                await log(f"Router '{router.__name__}' decided next step: {next_node}")
                current_node_name = next_node
            elif current_node_name in self.edges:
                current_node_name = self.edges[current_node_name]
            else:
                current_node_name = self.end_point

        await log("Workflow execution finished.")
        return run_id, state, logs