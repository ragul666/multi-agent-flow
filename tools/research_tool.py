from typing import Dict, Any, Tuple
from tools.mock_data import MOCK_RESEARCH
from core.logging import setup_logger
from core.config import config
import os
try:
    from tavily import TavilyClient
except ImportError:
    TavilyClient = None

logger = setup_logger(__name__)

class ResearchTool:
    """Research Tool that attempts to use Tavily for search, and falls back to mock data."""
    
    def __init__(self):
        self.tavily_client = None
        if config.tavily_api_key and TavilyClient:
            try:
                self.tavily_client = TavilyClient(api_key=config.tavily_api_key)
                logger.info("ResearchTool: Tavily client initialized successfully.")
            except Exception as e:
                logger.warning(f"ResearchTool: Failed to initialize Tavily client: {e}")
        else:
            logger.info("ResearchTool: No Tavily API key provided or tavily-python not installed. Using mock fallback.")

    def search_company(self, company_name: str) -> Tuple[Dict[str, Any], int]:
        """
        Searches for a company.
        Returns a tuple of (findings, confidence_score).
        """
        logger.info(f"ResearchTool: Searching for '{company_name}'")
        
        # Try Tavily first
        if self.tavily_client:
            try:
                logger.info("ResearchTool: Querying Tavily...")
                response = self.tavily_client.search(
                    query=f"latest news and financials for {company_name}", 
                    search_depth="advanced"
                )
                
                if response and 'results' in response and len(response['results']) > 0:
                    results = response['results']
                    # Synthesize findings from results
                    findings = {
                        "recent_news": results[0].get('content', 'N/A'),
                        "stock_info": results[1].get('content', 'N/A') if len(results) > 1 else 'N/A',
                        "key_developments": results[2].get('content', 'N/A') if len(results) > 2 else 'N/A'
                    }
                    logger.info("ResearchTool: Tavily search successful.")
                    return findings, 8  # High confidence
            except Exception as e:
                logger.error(f"ResearchTool: Tavily search failed: {e}. Falling back to mock data.")
                
        # Fallback to Mock Data
        logger.info("ResearchTool: Using mock data fallback.")
        for key, data in MOCK_RESEARCH.items():
            if company_name.lower() in key.lower():
                logger.info(f"ResearchTool: Found high-confidence mock match for '{company_name}'")
                return data, 9
                
        logger.warning(f"ResearchTool: No exact match found for '{company_name}' in mock data.")
        return {"error": f"No specific data found for '{company_name}'. Try 'Apple' or 'Tesla' for mock testing."}, 3

