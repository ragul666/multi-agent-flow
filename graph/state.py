from typing import Annotated, Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field
from langgraph.graph.message import add_messages
from datetime import datetime

class ResearchFindings(BaseModel):
    recent_news: str = ""
    stock_info: str = ""
    key_developments: str = ""

class AgentState(BaseModel):
    """
    Centralized graph state using Pydantic.
    LangGraph supports BaseModel natively in newer versions.
    """
    workflow_id: str = Field(default_factory=lambda: "default_workflow")
    messages: Annotated[list, add_messages] = Field(default_factory=list)
    conversation_history: List[str] = Field(default_factory=list)
    user_query: str = ""
    company_name: Optional[str] = None
    clarity_status: Optional[Literal["clear", "needs_clarification"]] = None
    interrupt_reason: Optional[str] = None
    research_findings: Optional[Dict[str, Any]] = None
    confidence_score: int = 0
    validation_result: Optional[Literal["sufficient", "insufficient"]] = None
    attempts: int = 0
    final_response: Optional[str] = None
    current_node: str = ""
    retry_history: List[str] = Field(default_factory=list)
    timestamps: Dict[str, datetime] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    resume_context: Optional[Dict[str, Any]] = None
