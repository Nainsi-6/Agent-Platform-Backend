from typing import Dict, Any

# --- Registry Storage ---
# We store functions here so the API can look them up by string name.
NODE_REGISTRY = {}
ROUTER_REGISTRY = {}

def register_node(name):
    def decorator(func):
        NODE_REGISTRY[name] = func
        return func
    return decorator

def register_router(name):
    def decorator(func):
        ROUTER_REGISTRY[name] = func
        return func
    return decorator

# --- Nodes (Option A: Code Review) ---

@register_node("extract_functions")
async def extract_functions(state: Dict[str, Any]):
    code = state.get("code", "")
    # Simulation: Extract fake function names
    state["functions"] = [line.split()[1] for line in code.split("\n") if line.startswith("def ")]
    return state

@register_node("check_complexity")
async def check_complexity(state: Dict[str, Any]):
    code = state.get("code", "")
    # Simulation: Count 'for' loops as complexity
    complexity = code.count("for ") * 5
    state["complexity_score"] = complexity
    return state

@register_node("detect_issues")
async def detect_issues(state: Dict[str, Any]):
    issues = []
    if "print(" in state.get("code", ""):
        issues.append("Avoid using print() in production.")
    state["issues"] = issues
    return state

@register_node("suggest_improvements")
async def suggest_improvements(state: Dict[str, Any]):
    current_score = state.get("quality_score", 0)
    # Simulate improvement: Bump score up by 25 each loop to eventually exit
    state["quality_score"] = current_score + 25 
    
    # Log the fix
    logs = state.get("logs", [])
    logs.append(f"Auto-fix applied. New Score: {state['quality_score']}")
    state["logs"] = logs
    return state

# --- Routers (Branching Logic) ---

@register_router("quality_gate")
def quality_gate(state: Dict[str, Any]) -> str:
    """
    Decides where to go next based on quality_score.
    Returns the name of the next node.
    """
    if state.get("quality_score", 0) < 80:
        return "improve" # Loop back
    return "END"     # Finish