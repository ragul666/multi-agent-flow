from typing import Optional, Literal
from pydantic import BaseModel, Field
from langchain_core.messages import HumanMessage, SystemMessage
from agents.base_agent import BaseAgent
from graph.state import AgentState
from core.constants import STATUS_CLEAR, STATUS_NEEDS_CLARIFICATION
from core.llm_factory import get_llm_for_agent

class ClarityOutput(BaseModel):
    clarity_status: Literal["clear", "needs_clarification"] = Field(
        description="Whether the user's query clearly identifies a company they want to research."
    )
    company_name: Optional[str] = Field(
        description="The extracted company name if the query is clear, or None if it is ambiguous."
    )
    interrupt_reason: Optional[str] = Field(
        description="If clarity_status is needs_clarification, provide a polite question asking the user which company they mean."
    )

class ClarityAgent(BaseAgent):
    """
    Clarity Agent:
    - Analyzes if the query is clear using LLM structured outputs.
    - Detects company presence.
    - If unclear, routes to interrupt.
    """
    def __init__(self):
        super().__init__("Clarity")
        # Initialize isolated LLM for this agent
        self.llm = get_llm_for_agent("clarity")
        # Bind the Pydantic schema for structured output
        self.structured_llm = self.llm.with_structured_output(ClarityOutput)

    def __call__(self, state: AgentState) -> dict:
        self.log_execution("Analyzing query clarity")
        
        messages = state.messages
        if not messages:
            return {}
            
        latest_msg = messages[-1].content
        context_company = state.company_name
        
        self.log_execution(f"Context Company: {context_company}")
        
        system_prompt = (
            "You are a Clarity Agent for a company research assistant.\n"
            "Your job is to determine if the user is asking about a specific company.\n"
            "If they use pronouns (it, they, their, CEO, competitors) and there is a known company in context, resolve it.\n"
            "If you resolve it using context, set clarity_status to 'clear' and return the company name.\n"
            f"Known context company: {context_company if context_company else 'None'}\n\n"
            "Return a structured response indicating if the query is 'clear' or 'needs_clarification'.\n"
            "If ambiguous, provide an 'interrupt_reason' asking for clarification."
        )
        
        self.log_execution("Invoking LLM for clarity assessment...")
        
        try:
            result: ClarityOutput = self.structured_llm.invoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=latest_msg)
            ])
            
            self.log_execution(f"LLM determined status: {result.clarity_status}")
            
            if result.clarity_status == STATUS_CLEAR:
                company = result.company_name or context_company
                self.log_execution(f"Detected company: {company}")
                return {
                    "clarity_status": STATUS_CLEAR,
                    "company_name": company,
                    "user_query": latest_msg,
                    "interrupt_reason": None
                }
            else:
                reason = result.interrupt_reason or "Could you please specify which company you are asking about?"
                self.log_execution(f"Requesting clarification: {reason}")
                return {
                    "clarity_status": STATUS_NEEDS_CLARIFICATION,
                    "interrupt_reason": reason,
                    "user_query": latest_msg
                }
        except Exception as e:
            self.log_execution(f"Error calling LLM: {e}. Falling back to default heuristics.")
            return {
                "clarity_status": STATUS_NEEDS_CLARIFICATION,
                "interrupt_reason": "I encountered an error. Could you please clearly specify the company name?"
            }
