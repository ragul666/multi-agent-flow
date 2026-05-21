# Multi-Agent Research Assistant

An enterprise-grade, multi-agent orchestration system built using LangGraph, LangChain, Groq, and Tavily. This system coordinates four specialized AI agents to execute research, handling dynamic routing and conversational memory.

## Architecture and Graph Flow

The system uses a LangGraph `StateGraph` with a strictly-typed Pydantic `AgentState` schema to route between specialized agents:

1. **Clarity Agent**: Parses the user query using structured LLM outputs. If ambiguous, it triggers a Human-In-The-Loop (HITL) interrupt to ask for clarification. If clear, it routes to the Research Agent.
2. **Research Agent**: Executes hybrid retrieval (Tavily Search API with a graceful fallback to mock data). Parses findings into JSON and assigns a dynamic confidence score (0-10).
3. **Validator Agent**: Evaluates research completeness against the initial query. If the confidence is below 6 or data is insufficient, it dynamically routes back to the Research Agent up to the configured retry limit (3).
4. **Synthesis Agent**: Consumes the conversation history and valid findings to output a cohesive Markdown summary.

### Flow Diagram

```mermaid
stateDiagram-v2
    [*] --> Clarity_Agent
    
    Clarity_Agent --> ask_human : Needs Clarification (Interrupt)
    ask_human --> Clarity_Agent : Human Input (Resume)
    
    Clarity_Agent --> Research_Agent : Clear / Contextual
    
    Research_Agent --> Validator_Agent
    
    Validator_Agent --> Research_Agent : Insufficient & Attempts < 3
    Validator_Agent --> Synthesis_Agent : Sufficient OR Attempts >= 3
    
    Synthesis_Agent --> [*]
```

## Setup Instructions

1. **Prerequisites**: Python 3.11+ and the `uv` package manager.
2. **Install Dependencies**:
    ```bash
    uv pip install -r requirements.txt
    ```
3. **Configuration**:
    Copy the example configuration to your active `.env`.
    ```bash
    cp .env.example .env
    ```
    Populate the `.env` file with your Groq API Keys (isolated per-agent mapping is supported) and Tavily API Key.

## Run Instructions

Run the interactive demonstration via the Terminal UI (TUI):
```bash
python main.py
```
*(Optional)* Add the `--debug` flag to enable granular system logs and view state transitions:
```bash
python main.py --debug
```

## Core Features and Handled Edge Cases

- **Human-In-The-Loop (HITL)**: If a query lacks specific context (e.g., "Tell me about it"), execution is natively paused using LangGraph's `interrupt_before`. State is persisted, and execution seamlessly resumes once human input is provided.
- **Contextual Memory**: Follow-up questions (e.g., "What about their competitors?") are handled by extracting the target context from the persistent conversation memory.
- **Hybrid Retrieval Strategy**: The `ResearchTool` handles actual network calls via Tavily natively, but guarantees execution during network failures or missing API keys via a seamless mock fallback.
- **Retry Orchestration**: If the search tool fails to return specific data, the Validator Agent detects the inadequacy and triggers a retry loop back to the Research Agent. It strictly adheres to `MAX_RETRIES` to prevent infinite loops, after which it safely hands off the best-effort data to the Synthesis Agent.
- **Pydantic Structured Outputs**: Every LLM interaction strictly utilizes `.with_structured_output()`, ensuring deterministic, strongly-typed JSON responses for all routing logic instead of regex parsing.
- **Observability**: The `BaseAgent` abstraction includes native logging hooks structurally mapped for distributed tracing platforms like Langfuse.
- **Isolated Model Provisioning**: The architecture supports assigning completely different API keys and models to individual agents via the `core/llm_factory.py`.
