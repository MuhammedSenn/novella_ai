import os
from typing import Annotated, Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import BaseMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from src.prompt import SYSTEM_PROMPT
from src.tools import check_book_database, manage_reading_list

load_dotenv()


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


def get_llm(provider: str | None = None, model: str | None = None):
    """LLM factory.

    Provider/model can be passed explicitly or configured via environment variables:
    - LLM_PROVIDER (default: "google")
    - LLM_MODEL (default: "gemini-2.5-flash")

    Imports are intentionally lazy to avoid importing provider SDKs unless needed.
    """

    resolved_provider = (provider or os.getenv("LLM_PROVIDER") or "google").strip()
    resolved_model = (model or os.getenv("LLM_MODEL") or "gemini-2.5-flash").strip()

    match resolved_provider.lower():
        case "google":
            from langchain_google_genai import ChatGoogleGenerativeAI

            return ChatGoogleGenerativeAI(
                model=resolved_model,
                temperature=0.2,
                convert_system_message_to_human=False,
            )
        case _:
            raise ValueError(f"Unknown LLM provider: {resolved_provider}")


tools = [check_book_database, manage_reading_list]


def agent_node(state: AgentState, llm_with_tools):
    messages = state["messages"]

    if not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


def should_continue(state: AgentState) -> Literal["tools", END]:
    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "tools"
    return END


def create_graph():
    memory = MemorySaver()

    llm = get_llm()
    llm_with_tools = llm.bind_tools(tools)

    workflow = StateGraph(AgentState)

    workflow.add_node("agent", lambda state: agent_node(state, llm_with_tools))
    workflow.add_node("tools", ToolNode(tools))

    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges("agent", should_continue)
    workflow.add_edge("tools", "agent")

    return workflow.compile(checkpointer=memory)
