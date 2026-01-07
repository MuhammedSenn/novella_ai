import json
from unittest.mock import (
    MagicMock,
)

import pytest


@pytest.fixture
def mock_env_vars(monkeypatch):
    """Mock environment variables for tests."""
    monkeypatch.setenv("GOOGLE_API_KEY", "test_api_key_123")


@pytest.fixture
def temp_reading_list(tmp_path, monkeypatch):
    """Create a temporary reading list file for testing."""
    reading_list_file = tmp_path / "test_reading_list.json"
    initial_data = ["The Great Gatsby", "1984"]
    with open(reading_list_file, "w", encoding="utf-8") as f:
        json.dump(initial_data, f)

    monkeypatch.setattr(
        "src.tools.file_path",
        str(reading_list_file),
        raising=False
    )

    return reading_list_file


@pytest.fixture
def mock_open_library_response():
    """Mock response from Open Library API."""
    return {
        "docs": [
            {
                "title": "The Great Gatsby",
                "author_name": ["F. Scott Fitzgerald"],
                "first_publish_year": 1925,
                "first_sentence": "In my younger and more vulnerable years...",
                "key": "/works/OL45883W",
                "cover_i": 12345,
            },
            {
                "title": "To Kill a Mockingbird",
                "author_name": ["Harper Lee"],
                "first_publish_year": 1960,
                "first_sentence": "When he was nearly thirteen...",
                "key": "/works/OL45874W",
                "cover_i": 54321,
            },
        ]
    }


@pytest.fixture
def mock_llm():
    """Mock LangChain LLM for testing."""
    mock = MagicMock()
    mock.invoke = MagicMock()
    mock.bind_tools = MagicMock(return_value=mock)
    return mock


@pytest.fixture
def agent_state():
    """Create a sample agent state for testing."""
    from langchain_core.messages import HumanMessage, SystemMessage

    return {
        "messages": [
            SystemMessage(content="You are a helpful assistant."),
            HumanMessage(content="Suggest a good book for beginners."),
        ]
    }
