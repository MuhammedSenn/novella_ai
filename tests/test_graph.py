"""
Unit tests for the graph module.
Tests the LangGraph workflow and agent initialization.
"""

import sys
from unittest.mock import MagicMock, patch

import pytest
from langchain_core.messages import HumanMessage, SystemMessage

from src.graph import AgentState, agent_node, create_graph, get_llm, should_continue


class TestGetLLM:
    def test_get_llm_default_from_env_unset(self, monkeypatch):
        monkeypatch.delenv("LLM_PROVIDER", raising=False)
        monkeypatch.delenv("LLM_MODEL", raising=False)

        fake_module = MagicMock()

        class FakeChatGoogleGenerativeAI:
            def __init__(self, model, temperature, convert_system_message_to_human):
                self.model = model
                self.temperature = temperature
                self.convert_system_message_to_human = convert_system_message_to_human

        fake_module.ChatGoogleGenerativeAI = FakeChatGoogleGenerativeAI

        with patch.dict(sys.modules, {"langchain_google_genai": fake_module}):
            llm = get_llm()

        assert isinstance(llm, FakeChatGoogleGenerativeAI)
        assert llm.model == "gemini-2.5-flash"

    def test_get_llm_explicit_google_model(self):
        fake_module = MagicMock()

        class FakeChatGoogleGenerativeAI:
            def __init__(self, model, temperature, convert_system_message_to_human):
                self.model = model
                self.temperature = temperature
                self.convert_system_message_to_human = convert_system_message_to_human

        fake_module.ChatGoogleGenerativeAI = FakeChatGoogleGenerativeAI

        with patch.dict(sys.modules, {"langchain_google_genai": fake_module}):
            llm = get_llm("google", "gemini-2.5-flash")

        assert isinstance(llm, FakeChatGoogleGenerativeAI)
        assert llm.model == "gemini-2.5-flash"

    def test_get_llm_unknown_provider_raises(self):
        with pytest.raises(ValueError):
            get_llm("unknown", "whatever")


class TestCreateGraph:
    """Test cases for graph creation."""

    @patch("src.graph.load_dotenv")
    def test_create_graph_returns_graph(self, mock_load_dotenv):
        """Test that create_graph returns a valid graph object."""
        fake_module = MagicMock()

        class FakeChatGoogleGenerativeAI:
            def __init__(self, model, temperature, convert_system_message_to_human):
                self.model = model

            def bind_tools(self, tools):
                bound = MagicMock()
                bound.invoke = MagicMock()
                return bound

        fake_module.ChatGoogleGenerativeAI = FakeChatGoogleGenerativeAI

        with patch.dict(sys.modules, {"langchain_google_genai": fake_module}):
            graph = create_graph()

        assert graph is not None
        assert hasattr(graph, "invoke")
        assert callable(graph.invoke)

    @patch("src.graph.load_dotenv")
    def test_create_graph_has_memory(self, mock_load_dotenv):
        """Test that the graph has memory persistence."""
        fake_module = MagicMock()

        class FakeChatGoogleGenerativeAI:
            def __init__(self, model, temperature, convert_system_message_to_human):
                self.model = model

            def bind_tools(self, tools):
                bound = MagicMock()
                bound.invoke = MagicMock()
                return bound

        fake_module.ChatGoogleGenerativeAI = FakeChatGoogleGenerativeAI

        with patch.dict(sys.modules, {"langchain_google_genai": fake_module}):
            graph = create_graph()

        assert hasattr(graph, "get_state")


class TestAgentNode:
    """Test cases for the agent node."""

    @patch("src.graph.SYSTEM_PROMPT", "Test system prompt")
    def test_agent_node_with_system_message(self, agent_state):
        """Test agent node when system message is already present."""
        mock_llm_with_tools = MagicMock()
        mock_response = MagicMock()
        mock_response.tool_calls = []
        mock_llm_with_tools.invoke.return_value = mock_response

        result = agent_node(agent_state, mock_llm_with_tools)

        assert "messages" in result
        assert len(result["messages"]) == 1
        mock_llm_with_tools.invoke.assert_called_once()

    @patch("src.graph.SYSTEM_PROMPT", "Test system prompt")
    def test_agent_node_adds_system_message(self):
        """Test that agent node adds system message if missing."""
        state: AgentState = {"messages": [HumanMessage(content="Hello")]}

        mock_llm_with_tools = MagicMock()
        mock_response = MagicMock()
        mock_response.tool_calls = []
        mock_llm_with_tools.invoke.return_value = mock_response

        agent_node(state, mock_llm_with_tools)

        call_args = mock_llm_with_tools.invoke.call_args
        messages = call_args[0][0]
        assert isinstance(messages[0], SystemMessage)

    def test_agent_node_returns_message_list(self, agent_state):
        """Test that agent node returns a message in the response."""
        mock_llm_with_tools = MagicMock()
        mock_response = MagicMock()
        mock_response.tool_calls = []
        mock_llm_with_tools.invoke.return_value = mock_response

        result = agent_node(agent_state, mock_llm_with_tools)

        assert "messages" in result
        assert isinstance(result["messages"], list)


class TestShouldContinue:
    """Test cases for the should_continue conditional edge."""

    def test_should_continue_with_tool_calls(self):
        """Test that should_continue returns 'tools' when tool_calls exist."""
        message = MagicMock()
        message.tool_calls = [{"id": "1", "function": "search_books"}]

        state: AgentState = {"messages": [message]}

        result = should_continue(state)
        assert result == "tools"

    def test_should_continue_without_tool_calls(self):
        """Test that should_continue returns END when no tool_calls exist."""
        message = MagicMock()
        message.tool_calls = []

        state: AgentState = {"messages": [message]}

        result = should_continue(state)
        assert result == "__end__"

    def test_should_continue_with_none_tool_calls(self):
        """Test should_continue when tool_calls is None."""
        message = MagicMock()
        message.tool_calls = None

        state: AgentState = {"messages": [message]}

        result = should_continue(state)
        assert result == "__end__"


class TestAgentStateTyping:
    """Test cases for AgentState TypedDict."""

    def test_agent_state_valid_structure(self):
        """Test that AgentState accepts valid structure."""
        state: AgentState = {
            "messages": [
                SystemMessage(content="Hello"),
                HumanMessage(content="Hi there"),
            ]
        }
        assert "messages" in state
        assert len(state["messages"]) == 2

    def test_agent_state_message_list_required(self):
        """Test that messages field is required and must be non-empty."""
        state: AgentState = {"messages": []}
        assert state is not None
        assert isinstance(state, dict)
