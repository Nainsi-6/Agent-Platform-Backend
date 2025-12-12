from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class NodeDef(BaseModel):
    name: str
    function: str  # Must match a key in the Registry

class EdgeDef(BaseModel):
    source: str
    target: Optional[str] = None # For standard edges
    router: Optional[str] = None # For conditional edges (branching)

class CreateGraphRequest(BaseModel):
    nodes: List[NodeDef]
    edges: List[EdgeDef]
    entry_point: str

class RunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]

class RunResponse(BaseModel):
    run_id: str
    final_state: Dict[str, Any]
    execution_log: List[str]