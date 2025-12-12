# AI Agent Workflow Engine

A lightweight, graph-based workflow engine built with FastAPI. It allows defining nodes (functions) and edges (transitions) to create stateful agent workflows with support for branching, looping, and async execution.

## Features
- **Dynamic Graph Creation:** Define nodes and edges via JSON API.
- **State Management:** Shared state dictionary passed between nodes.
- **Conditional Routing:** Support for branching and loops (e.g., `while score < threshold`).
- **Real-time Logs:** WebSocket endpoint for streaming execution updates.

## Project Structure
- `/app`: Contains the core engine logic and node registry.
- `main.py`: FastAPI application with endpoints.
- `registry.py`: Implements the "Code Review Agent" sample workflow (Option A).

## How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt