from langgraph.graph import StateGraph,START,END
from app.agents.repository_agent import repository_agent
from app.state import AgentState

workflow = StateGraph(AgentState)
workflow.add_node("repository", repository_agent)
workflow.add_edge(START, "repository")
workflow.add_edge("repository", END)
graph=workflow.compile()