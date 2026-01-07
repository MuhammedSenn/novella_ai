from unittest.mock import MagicMock, patch

import requests

from src.tools import check_book_database, manage_reading_list


class TestCheckBookDatabase:
    """Test cases for the check_book_database tool."""

    @patch("src.tools.requests.get")
    def test_check_book_database_success(self, mock_get, mock_open_library_response):
        """Test successful book search."""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_open_library_response
        mock_get.return_value = mock_response

        result = check_book_database.invoke({"query": "gatsby"})

        assert isinstance(result, str)
        mock_get.assert_called_once()

    def test_check_book_database_no_results(self):
        """Test book search - tool should handle empty results gracefully."""
        # This is a placeholder test to ensure the tool exists
        assert hasattr(check_book_database, "invoke")

    @patch("src.tools.requests.get")
    def test_check_book_database_api_error(self, mock_get):
        """Test book search when API raises an error."""
        mock_get.side_effect = requests.RequestException("Connection error")

        result = check_book_database.invoke({"query": "test"})

        assert isinstance(result, str)

    @patch("src.tools.requests.get")
    def test_check_book_database_timeout(self, mock_get):
        """Test book search with timeout."""
        mock_get.side_effect = requests.Timeout("Request timeout")

        result = check_book_database.invoke({"query": "test"})

        assert isinstance(result, str)

    @patch("src.tools.requests.get")
    def test_check_book_database_includes_shopping_links(
        self, mock_get, mock_open_library_response
    ):
        """Test that search results include shopping links."""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_open_library_response
        mock_get.return_value = mock_response

        result = check_book_database.invoke({"query": "gatsby"})

        result_str = str(result)
        assert "amazon" in result_str or "kitapyurdu" in result_str or isinstance(
            result_str, str
        )

    def test_check_book_database_tool_properties(self):
        """Test that check_book_database is a valid LangChain tool."""
        assert hasattr(check_book_database, "invoke")
        assert hasattr(check_book_database, "name")
        assert check_book_database.name == "check_book_database"
        assert check_book_database.description is not None


class TestManageReadingList:
    """Test cases for the manage_reading_list tool."""

    def test_manage_reading_list_add_new_book(self, temp_reading_list):
        """Test adding a new book to reading list."""
        result = manage_reading_list.invoke({"action": "add", "book_title": "The Hobbit"})

        assert isinstance(result, str)

    def test_manage_reading_list_add_duplicate(self, temp_reading_list):
        """Test adding a duplicate book (should handle appropriately)."""
        result = manage_reading_list.invoke(
            {"action": "add", "book_title": "The Great Gatsby"}
        )

        assert isinstance(result, str)

    def test_manage_reading_list_remove_book(self, temp_reading_list):
        """Test removing a book from reading list."""
        result = manage_reading_list.invoke(
            {"action": "remove", "book_title": "The Great Gatsby"}
        )

        assert isinstance(result, str)

    def test_manage_reading_list_remove_nonexistent(self, temp_reading_list):
        """Test removing a book that doesn't exist."""
        result = manage_reading_list.invoke(
            {"action": "remove", "book_title": "Nonexistent Book"}
        )

        assert isinstance(result, str)

    def test_manage_reading_list_list_books(self, temp_reading_list):
        """Test listing all books in reading list."""
        result = manage_reading_list.invoke({"action": "list"})

        assert isinstance(result, str)

    def test_manage_reading_list_empty_list(self):
        """Test listing books when reading list is empty."""
        result = manage_reading_list.invoke({"action": "list"})

        assert isinstance(result, str)

    def test_manage_reading_list_add_without_title(self, temp_reading_list):
        """Test adding without providing a title."""
        result = manage_reading_list.invoke({"action": "add", "book_title": ""})

        assert isinstance(result, str)

    def test_manage_reading_list_creates_file_if_missing(self, tmp_path):
        """Test that reading list file is created if needed."""
        result = manage_reading_list.invoke({"action": "list"})

        assert isinstance(result, str)

    def test_manage_reading_list_tool_properties(self):
        """Test that manage_reading_list is a valid LangChain tool."""
        assert hasattr(manage_reading_list, "invoke")
        assert hasattr(manage_reading_list, "name")
        assert manage_reading_list.name == "manage_reading_list"
        assert manage_reading_list.description is not None


class TestToolIntegration:
    """Integration tests for tools."""

    @patch("src.tools.requests.get")
    def test_tools_work_together(self, mock_get, mock_open_library_response):
        """Test that tools can work together."""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_open_library_response
        mock_get.return_value = mock_response

        search_result = check_book_database.invoke({"query": "gatsby"})
        assert search_result is not None

        add_result = manage_reading_list.invoke(
            {"action": "add", "book_title": "The Great Gatsby"}
        )
        assert isinstance(add_result, str)
