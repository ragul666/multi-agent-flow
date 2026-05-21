from typing import Literal
from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage
from agents.base_agent import BaseAgent
from graph.state import AgentState
from core.constants import STATUS_SUFFICIENT, STATUS_INSUFFICIENT
from core.llm_factory import get_llm_for_agent
import json

class ValidatorOutput(BaseModel):
    validation_result: Literal["sufficient", "insufficient"] = Field(
        description="Whether the research findings are sufficient to answer the user's implicit or explicit query."
    )
    reasoning: str = Field(
        description="A brief explanation for the validation result."
    )

class ValidatorAgent(BaseAgent):
    """
    Validator Agent:
    - Validates research completeness using an LLM.
    """
    def __init__(self):
        super().__init__("Validator")
        self.llm = get_llm_for_agent("validator")
        self.structured_llm = self.llm.with_structured_output(ValidatorOutput)

    def __call__(self, state: AgentState) -> dict:
        self.log_execution("Validating research quality")
        
        confidence = state.confidence_score
        findings = state.research_findings
        query = state.user_query
        
        system_prompt = (
            "You are a Quality Assurance Validator Agent.\n"
            "Review the user query, the research findings, and the confidence score.\n"
            "Determine if the findings are sufficient to answer the query.\n"
            "If the confidence score is < 6 or the findings contain 'error', it is strictly 'insufficient'.\n"
            "Output a structured response indicating 'sufficient' or 'insufficient' with a brief reasoning."
        )
        
        try:
            self.log_execution("Invoking LLM to validate research...")
            result: ValidatorOutput = self.structured_llm.invoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"Query: {query}\nConfidence: {confidence}\nFindings: {json.dumps(findings)}")
            ])
            
            result_status = result.validation_result
            self.log_execution(f"Validation result: {result_status} - Reasoning: {result.reasoning}")
        except Exception as e:
            self.log_execution(f"LLM validation failed: {e}. Falling back to heuristic validation.")
            is_sufficient = confidence >= 6 and findings and "error" not in findings
            result_status = STATUS_SUFFICIENT if is_sufficient else STATUS_INSUFFICIENT
            
        return {
            "validation_result": result_status
        }

