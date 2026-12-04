from typing import TypedDict

class AgentState(TypedDict):
    user_request: str
    agent_response: str