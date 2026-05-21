from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage
from agents.base_agent import BaseAgent
from graph.state import AgentState
from tools.research_tool import ResearchTool
from core.llm_factory import get_llm_for_agent
from datetime import datetime, timezone
import json

class ResearchAgentOutput(BaseModel):
    findings: Dict[str, Any] = Field(
        description="Structured dictionary of findings (e.g. recent_news, stock_info, key_developments).",
        default_factory=dict
    )
    confidence_score: int = Field(
        description="Integer between 0 and 10 representing the quality and completeness of the findings."
    )

class ResearchAgent(BaseAgent):
    """
    Research Agent:
    - Retrieves company information using ResearchTool.
    - Uses LLM to process data and assign confidence score.
    """
    def __init__(self):
        super().__init__("Research")
        self.tool = ResearchTool()
        self.llm = get_llm_for_agent("research")
        self.structured_llm = self.llm.with_structured_output(ResearchAgentOutput)

    def __call__(self, state: AgentState) -> dict:
        company = state.company_name
        self.log_execution(f"Initiating research for: {company}")
        
        if not company:
            self.log_execution("No company specified, aborting research.")
            return {"confidence_score": 0}
            
        raw_findings, tool_confidence = self.tool.search_company(company)
        
        # Use LLM to format findings and evaluate confidence
        system_prompt = (
            "You are a Research Analyst Agent.\n"
            "Your task is to take raw research data retrieved from a search tool, "
            "and format it into a clear, structured JSON dictionary (recent_news, stock_info, key_developments).\n"
            "Also, assign a confidence score (0-10) based on how well this data covers the company.\n"
            "If the data contains an 'error' or is empty, assign a score < 6."
        )
        
        try:
            self.log_execution("Invoking LLM to analyze research findings...")
            result: ResearchAgentOutput = self.structured_llm.invoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"Company: {company}\nRaw Data: {json.dumps(raw_findings)}")
            ])
            
            findings = result.findings
            confidence = result.confidence_score
        except Exception as e:
            self.log_execution(f"LLM analysis failed: {e}. Falling back to tool defaults.")
            findings = raw_findings
            confidence = tool_confidence
            
        # Add to attempt history
        new_attempts = state.attempts + 1
        
        self.log_execution(f"Research completed. Confidence: {confidence}/10, Attempt: {new_attempts}")
        
        return {
            "research_findings": findings,
            "confidence_score": confidence,
            "attempts": new_attempts,
            "metadata": {
                **state.metadata,
                "last_research_time": datetime.now(timezone.utc).isoformat()
            }
        }

