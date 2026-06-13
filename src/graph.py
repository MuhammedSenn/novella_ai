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


def get_llm(provider: str, model: str):
    provider_normalized = (provider or "").strip().lower()

    if provider_normalized == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=model, temperature=0.2, convert_system_message_to_human=False
        )

    if provider_normalized == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=model, temperature=0.2)

    if provider_normalized == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(model=model, temperature=0.2)

    if provider_normalized == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(model=model, temperature=0.2)

    raise ValueError(f"Unknown LLM provider: {provider}")


_provider = os.getenv("LLM_PROVIDER", "google")
_model = os.getenv("LLM_MODEL", "gemini-2.5-flash")

# Lazily initialized so importing this module doesn't require provider SDKs.
llm = None
llm_with_tools = None

tools = [check_book_database, manage_reading_list]


def _get_llm_with_tools():
    global llm, llm_with_tools

    if llm_with_tools is None:
        llm = get_llm(_provider, _model)
        llm_with_tools = llm.bind_tools(tools)

    return llm_with_tools


def agent_node(state: AgentState):
    messages = state["messages"]

    if not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

    response = _get_llm_with_tools().invoke(messages)
    return {"messages": [response]}


def should_continue(state: AgentState) -> Literal["tools", END]:
    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "tools"
    return END


def create_graph():
    memory = MemorySaver()

    workflow = StateGraph(AgentState)

    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", ToolNode(tools))

    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges("agent", should_continue)
    workflow.add_edge("tools", "agent")

    return workflow.compile(checkpointer=memory)
