import uuid
from langchain_core.messages import HumanMessage
from graph.workflow import create_workflow
from core.logging import setup_logger, langfuse_mock
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.markdown import Markdown

logger = setup_logger("main")
console = Console()

def print_separator(title: str):
    console.print(f"\n[bold green]{'='*20} {title} {'='*20}[/bold green]\n")

def run_demo():
    console.print(Panel.fit("[bold blue]Enterprise Multi-Agent Research System[/bold blue]", border_style="blue"))
    
    graph = create_workflow()
    workflow_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": workflow_id}}
    
    langfuse_mock.trace_workflow(workflow_id, "STARTED")
    console.print(f"[dim]Workflow ID initialized: {workflow_id}[/dim]\n")
    
    # ---------------------------------------------------------
    # SCENARIO 1: UNCLEAR QUERY -> INTERRUPT -> RESUME
    # ---------------------------------------------------------
    print_separator("SCENARIO 1: UNCLEAR QUERY -> HITL INTERRUPT")
    
    # Turn 1: Unclear query
    query = "Tell me about the company"
    initial_input = {"messages": [HumanMessage(content=query)], "workflow_id": workflow_id}
    
    console.print(Panel(query, title="[bold]User Input[/bold]", border_style="cyan"))
    
    # Run graph until interrupt
    for event in graph.stream(initial_input, config=config):
        for k, v in event.items():
            if k == "clarity_agent" and v.get("clarity_status") == "needs_clarification":
                console.print(f"\n[bold yellow]System Intervention Required:[/bold yellow] {v.get('interrupt_reason')}")
                langfuse_mock.trace_workflow(workflow_id, "INTERRUPTED_FOR_CLARIFICATION")
                
    # Check if graph is suspended
    state = graph.get_state(config)
    if state.next and state.next[0] == 'ask_human':
        console.print("[dim italic]Graph execution suspended. Waiting for human input...[/dim italic]\n")
        
        # Turn 2: Human Clarification
        clarification = Prompt.ask("[bold magenta]User Clarification[/bold magenta] (e.g. 'I mean Apple')")
        
        console.print(f"\n[dim]Resuming Workflow {workflow_id}...[/dim]")
        langfuse_mock.trace_workflow(workflow_id, "RESUMED_FROM_INTERRUPT")
        
        # Update state directly as the human input
        graph.update_state(config, {"messages": [HumanMessage(content=clarification)]})
        
        # Continue execution
        for event in graph.stream(None, config=config):
            for k, v in event.items():
                if k == "synthesis_agent" and v.get("final_response"):
                    console.print("\n[bold green]Final Synthesized Response:[/bold green]")
                    console.print(Panel(Markdown(v.get("final_response")), border_style="green"))
                    
    # ---------------------------------------------------------
    # SCENARIO 2: MULTI-TURN CONTEXT
    # ---------------------------------------------------------
    print_separator("SCENARIO 2: CONTEXTUAL FOLLOW-UP")
    
    follow_up = Prompt.ask("[bold magenta]User Follow-up Query[/bold magenta] (e.g. 'What about their competitors?')")
    
    langfuse_mock.trace_workflow(workflow_id, "FOLLOW_UP_QUERY")
    
    for event in graph.stream({"messages": [HumanMessage(content=follow_up)]}, config=config):
        for k, v in event.items():
            if k == "synthesis_agent" and v.get("final_response"):
                console.print("\n[bold green]Final Synthesized Response:[/bold green]")
                console.print(Panel(Markdown(v.get("final_response")), border_style="green"))
                
    langfuse_mock.trace_workflow(workflow_id, "COMPLETED")
    console.print("\n[bold blue]Demo Execution Completed Successfully.[/bold blue]")

if __name__ == "__main__":
    import argparse
    import logging
    
    parser = argparse.ArgumentParser(description="Enterprise Multi-Agent Research Assistant")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    args = parser.parse_args()
    
    if args.debug:
        logger.setLevel(logging.DEBUG)
        console.print("[dim yellow]Debug mode enabled.[/dim yellow]")
        
    try:
        run_demo()
    except KeyboardInterrupt:
        console.print("\n[bold red]Execution manually interrupted by user.[/bold red]")
    except Exception as e:
        console.print_exception()

