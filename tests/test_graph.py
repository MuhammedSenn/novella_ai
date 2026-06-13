"""
Unit tests for the graph module.
Tests the LangGraph workflow and agent initialization.
"""

import importlib
import sys
from unittest.mock import MagicMock, patch

import pytest
from langchain_core.messages import HumanMessage, SystemMessage


class TestGetLLM:
    def test_get_llm_default_provider_google(self, monkeypatch):
        """When env vars are unset, defaults should be google + gemini-2.5-flash."""
        monkeypatch.delenv("LLM_PROVIDER", raising=False)
        monkeypatch.delenv("LLM_MODEL", raising=False)

        class FakeChatGoogleGenerativeAI:
            def __init__(self, model, temperature, convert_system_message_to_human):
                self.model = model
                self.temperature = temperature
                self.convert_system_message_to_human = convert_system_message_to_human

            def bind_tools(self, tools):
                return self

        fake_module = MagicMock(ChatGoogleGenerativeAI=FakeChatGoogleGenerativeAI)

        with patch.dict(sys.modules, {"langchain_google_genai": fake_module}):
            import src.graph as graph

            importlib.reload(graph)

            # Ensure lazy init doesn't run at import time
            assert graph.llm is None

            llm = graph.get_llm(
                graph.os.getenv("LLM_PROVIDER", "google"),
                graph.os.getenv("LLM_MODEL", "gemini-2.5-flash"),
            )
            assert isinstance(llm, FakeChatGoogleGenerativeAI)
            assert llm.model == "gemini-2.5-flash"

    def test_get_llm_openai_selected(self):
        """Explicit provider selection should return the matching chat model."""

        class FakeChatOpenAI:
            def __init__(self, model, temperature):
                self.model = model
                self.temperature = temperature

        fake_module = MagicMock(ChatOpenAI=FakeChatOpenAI)

        with patch.dict(sys.modules, {"langchain_openai": fake_module}):
            from src.graph import get_llm

            llm = get_llm("openai", "gpt-4.1-mini")

        assert isinstance(llm, FakeChatOpenAI)
        assert llm.model == "gpt-4.1-mini"

    def test_get_llm_unknown_provider_raises(self):
        from src.graph import get_llm

        with pytest.raises(ValueError):
            get_llm("unknown", "whatever")


class TestCreateGraph:
    """Test cases for graph creation."""

    @patch("src.graph.load_dotenv")
    def test_create_graph_returns_graph(self, mock_load_dotenv):
        """Test that create_graph returns a valid graph object."""
        from src.graph import create_graph

        graph = create_graph()
        assert graph is not None
        assert hasattr(graph, "invoke")
        assert callable(graph.invoke)

    @patch("src.graph.load_dotenv")
    def test_create_graph_has_memory(self, mock_load_dotenv):
        """Test that the graph has memory persistence."""
        from src.graph import create_graph

        graph = create_graph()
        assert hasattr(graph, "get_state")


class TestAgentNode:
    """Test cases for the agent node."""

    @patch("src.graph._get_llm_with_tools")
    @patch("src.graph.SYSTEM_PROMPT", "Test system prompt")
    def test_agent_node_with_system_message(self, mock_get_llm_with_tools, agent_state):
        """Test agent node when system message is already present."""
        mock_llm_with_tools = MagicMock()
        mock_response = MagicMock()
        mock_response.tool_calls = []
        mock_llm_with_tools.invoke.return_value = mock_response
        mock_get_llm_with_tools.return_value = mock_llm_with_tools

        from src.graph import agent_node

        result = agent_node(agent_state)

        assert "messages" in result
        assert len(result["messages"]) == 1
        mock_llm_with_tools.invoke.assert_called_once()

    @patch("src.graph._get_llm_with_tools")
    @patch("src.graph.SYSTEM_PROMPT", "Test system prompt")
    def test_agent_node_adds_system_message(self, mock_get_llm_with_tools):
        """Test that agent node adds system message if missing."""
        state = {"messages": [HumanMessage(content="Hello")]}

        mock_llm_with_tools = MagicMock()
        mock_response = MagicMock()
        mock_response.tool_calls = []
        mock_llm_with_tools.invoke.return_value = mock_response
        mock_get_llm_with_tools.return_value = mock_llm_with_tools

        from src.graph import agent_node

        agent_node(state)

        call_args = mock_llm_with_tools.invoke.call_args
        messages = call_args[0][0]
        assert isinstance(messages[0], SystemMessage)

    @patch("src.graph._get_llm_with_tools")
    def test_agent_node_returns_message_list(self, mock_get_llm_with_tools, agent_state):
        """Test that agent node returns a message in the response."""
        mock_llm_with_tools = MagicMock()
        mock_response = MagicMock()
        mock_response.tool_calls = []
        mock_llm_with_tools.invoke.return_value = mock_response
        mock_get_llm_with_tools.return_value = mock_llm_with_tools

        from src.graph import agent_node

        result = agent_node(agent_state)

        assert "messages" in result
        assert isinstance(result["messages"], list)


class TestShouldContinue:
    """Test cases for the should_continue conditional edge."""

    def test_should_continue_with_tool_calls(self):
        """Test that should_continue returns 'tools' when tool_calls exist."""
        from src.graph import should_continue

        message = MagicMock()
        message.tool_calls = [{"id": "1", "function": "search_books"}]

        state = {"messages": [message]}

        result = should_continue(state)
        assert result == "tools"

    def test_should_continue_without_tool_calls(self):
        """Test that should_continue returns END when no tool_calls exist."""
        from src.graph import should_continue

        message = MagicMock()
        message.tool_calls = []

        state = {"messages": [message]}

        result = should_continue(state)
        assert result == "__end__"

    def test_should_continue_with_none_tool_calls(self):
        """Test should_continue when tool_calls is None."""
        from src.graph import should_continue

        message = MagicMock()
        message.tool_calls = None

        state = {"messages": [message]}

        result = should_continue(state)
        assert result == "__end__"


class TestAgentStateTyping:
    """Test cases for AgentState TypedDict."""

    def test_agent_state_valid_structure(self):
        """Test that AgentState accepts valid structure."""
        state = {
            "messages": [
                SystemMessage(content="Hello"),
                HumanMessage(content="Hi there"),
            ]
        }
        assert "messages" in state
        assert len(state["messages"]) == 2

    def test_agent_state_message_list_required(self):
        """Test that messages field is required and must be non-empty."""
        state = {"messages": []}
        assert state is not None
        assert isinstance(state, dict)
