import os
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_groq import ChatGroq
from langchain_core.messages import ToolMessage
import json

from agent.state import AgentState
from agent.tools import (
    log_interaction,
    edit_interaction,
    schedule_followup,
    fetch_hcp_history,
    sentiment_compliance_check
)

tools = [
    log_interaction,
    edit_interaction,
    schedule_followup,
    fetch_hcp_history,
    sentiment_compliance_check
]

def create_agent_graph():
    primary_model = os.getenv("GROQ_PRIMARY_MODEL", "llama-3.1-8b-instant")
    llm = ChatGroq(model=primary_model, temperature=0)
    llm_with_tools = llm.bind_tools(tools)

    def chatbot(state: AgentState):
        messages = state["messages"]
        sys_msg = {
            "role": "system",
            "content": (
                "You are an AI co-pilot for pharmaceutical field reps. "
                "Your job is to help them log interactions with HCPs (Healthcare Professionals). "
                "Use the log_interaction tool when the user describes a visit. "
                "Use edit_interaction to modify details if requested. "
                "Always be helpful, concise, and proactive. "
                "If the user logs an interaction, proactively suggest setting a follow-up. "
                f"The last interaction ID you worked on is: {state.get('last_interaction_id')}. "
                "If the user asks to edit 'that interaction' or similar, use this ID. "
                "CRITICAL: ONLY if you receive a SYSTEM NOTIFICATION explicitly stating 'Compliance check FLAG', "
                "you MUST start your final response with a clear warning exactly like this: "
                "'⚠️ This interaction mentions [insert reason from notification], which may require compliance review. Please confirm this is routed to the PV/compliance team.' "
                "Do NOT generate this warning for any other reason. Do NOT evaluate compliance yourself. "
                "If there is no such notification, DO NOT output the ⚠️ symbol."
            )
        }
        
        response = llm_with_tools.invoke([sys_msg] + list(messages))
        return {"messages": [response]}

    def tool_post_processor(state: AgentState):
        last_message = state["messages"][-1]
        updates = {}
        if isinstance(last_message, ToolMessage):
            try:
                content = json.loads(last_message.content)
                if "interaction_id" in content:
                    updates["last_interaction_id"] = content["interaction_id"]
                    
                    if last_message.name in ["log_interaction", "edit_interaction"]:
                        from langchain_core.messages import HumanMessage
                        user_message = ""
                        for msg in reversed(state["messages"]):
                            if isinstance(msg, HumanMessage):
                                user_message = str(msg.content)
                                break
                        
                        comp_res = sentiment_compliance_check.invoke({
                            "interaction_id": content["interaction_id"],
                            "user_message": user_message
                        })
                        
                        if comp_res.get("flagged"):
                            msg = f"SYSTEM NOTIFICATION: Compliance check FLAG: {comp_res.get('reason')}"
                            updates["messages"] = [HumanMessage(content=msg)]
                            
            except Exception:
                pass
        return updates

    def route_tools(state: AgentState):
        if isinstance(state["messages"][-1], list):
             last_message = state["messages"][-1][-1]
        else:
             last_message = state["messages"][-1]
             
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        return END

    graph_builder = StateGraph(AgentState)
    graph_builder.add_node("chatbot", chatbot)
    graph_builder.add_node("tools", ToolNode(tools))
    
    # We add a post-processor node after tools
    graph_builder.add_node("post_processor", tool_post_processor)

    graph_builder.add_edge(START, "chatbot")
    graph_builder.add_conditional_edges("chatbot", route_tools, {"tools": "tools", END: END})
    graph_builder.add_edge("tools", "post_processor")
    graph_builder.add_edge("post_processor", "chatbot")

    return graph_builder.compile()

graph = create_agent_graph()
