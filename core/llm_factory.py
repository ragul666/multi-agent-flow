from langchain_groq import ChatGroq
from core.config import config
from core.logging import setup_logger

logger = setup_logger(__name__)

def get_llm_for_agent(agent_name: str) -> ChatGroq:
    """
    Factory to retrieve a configured ChatGroq instance for a specific agent.
    Each agent uses its isolated API key from the environment.
    """
    keys_map = {
        "clarity": config.clarity_api_key,
        "research": config.research_api_key,
        "validator": config.validator_api_key,
        "synthesis": config.synthesis_api_key,
    }
    
    agent_key = agent_name.lower()
    api_key = keys_map.get(agent_key)
    
    if not api_key:
        logger.warning(f"No API key found for agent '{agent_name}'. Falling back to a placeholder (which will fail if called).")
        api_key = "placeholder"
        
    return ChatGroq(
        model=config.model_name,
        temperature=config.temperature,
        api_key=api_key
    )
