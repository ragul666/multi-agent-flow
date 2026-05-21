from agents.base_agent import BaseAgent
from graph.state import AgentState
from langchain_core.messages import AIMessage, SystemMessage, HumanMessage
from core.llm_factory import get_llm_for_agent
import json

class SynthesisAgent(BaseAgent):
    """
    Synthesis Agent:
    - Generates final human-readable answer using an LLM.
    - Uses retrieved context and conversation history.
    """
    def __init__(self):
        super().__init__("Synthesis")
        self.llm = get_llm_for_agent("synthesis")

    def __call__(self, state: AgentState) -> dict:
        self.log_execution("Synthesizing final response")
        
        company = state.company_name
        findings = state.research_findings
        query = state.user_query
        
        if not findings or "error" in findings:
            response = f"I'm sorry, I couldn't find sufficient information about {company or 'the requested company'} based on my available data."
            self.log_execution("Synthesis complete (insufficient data fallback).")
            return {
                "final_response": response,
                "messages": [AIMessage(content=response)]
            }
            
        system_prompt = (
            "You are a Senior Research Synthesis Agent.\n"
            "Your goal is to synthesize the provided research findings to answer the user's query.\n"
            "Use clear Markdown formatting. Be concise but highly informative.\n"
            "Highlight key financial numbers and important developments."
        )
        
        try:
            self.log_execution("Invoking LLM to generate final synthesis...")
            result = self.llm.invoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"User Query: {query}\nCompany: {company}\nFindings: {json.dumps(findings)}")
            ])
            response = result.content
        except Exception as e:
            self.log_execution(f"LLM synthesis failed: {e}. Falling back to default formatting.")
            response = f"Here is the research summary for {company}:\n\n"
            response += f"- **Recent News:** {findings.get('recent_news', 'N/A')}\n"
            response += f"- **Stock Info:** {findings.get('stock_info', 'N/A')}\n"
            response += f"- **Key Developments:** {findings.get('key_developments', 'N/A')}"
            
        self.log_execution("Synthesis complete.")
        return {
            "final_response": response,
            "messages": [AIMessage(content=response)]
        }

