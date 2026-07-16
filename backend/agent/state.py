from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    last_interaction_id: int | None
    pending_confirmation: bool | None
    current_interaction_draft: dict | None
