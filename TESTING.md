# Testing Guide for Novella AI

This guide provides instructions for writing and running tests in the Novella AI project.

## 📋 Test File Structure

```
tests/
├── __init__.py           # Test package
├── conftest.py           # Pytest configuration and shared fixtures
├── test_graph.py         # Graph and agent workflow tests
├── test_tools.py         # Book database and reading list tool tests
└── test_prompt.py        # System prompt validation tests
```

## 🚀 Running Tests

### Run All Tests
```bash
pytest
```

### Run a Specific Test File
```bash
pytest tests/test_graph.py
pytest tests/test_tools.py
pytest tests/test_prompt.py
```

### Run a Specific Test Class
```bash
pytest tests/test_graph.py::TestCreateGraph
pytest tests/test_tools.py::TestManageReadingList
```

### Run a Specific Test Function
```bash
pytest tests/test_graph.py::TestCreateGraph::test_create_graph_returns_graph
```

### Run with Coverage Report
```bash
pytest --cov=src --cov-report=html
# View report: htmlcov/index.html
```

### Run in Verbose Mode (Detailed Output)
```bash
pytest -v
pytest -vv  # More detailed
```

### Fast Failure Mode (Stop on First Error)
```bash
pytest -x
pytest --maxfail=3  # Stop after 3 failures
```

## 🔧 Fixtures (Test Helpers)

Fixtures defined in `conftest.py`:

### `mock_env_vars`
Mocks environment variables for testing Google API Key.

```python
def test_with_api_key(mock_env_vars):
    # Test code
    pass
```

### `temp_reading_list`
Creates a temporary reading list file for testing.

```python
def test_reading_list(temp_reading_list):
    # temp_reading_list is a Path object
    with open(temp_reading_list) as f:
        data = json.load(f)
```

### `mock_open_library_response`
Provides a mock response from Open Library API.

```python
def test_book_search(mock_open_library_response):
    # Response is prepared
    pass
```

### `agent_state`
Returns a sample agent state.

```python
def test_agent(agent_state):
    result = agent_node(agent_state)
```

## 📝 Writing Tests

### Writing a Simple Test

```python
# tests/test_example.py
import pytest

def test_simple_function():
    """Test a simple function."""
    result = 2 + 2
    assert result == 4
```

### Writing Tests with Mocks

```python
from unittest.mock import patch, MagicMock

@patch("src.tools.requests.get")
def test_api_call(mock_get):
    """Test an API call."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"title": "Test Book"}
    mock_get.return_value = mock_response
    
    # Test code
    assert mock_get.called
```

### Using Fixtures Together

```python
def test_with_fixture(temp_reading_list, mock_env_vars):
    """Use fixtures together."""
    # Both temp_reading_list and mock_env_vars are available
    pass
```

### Testing Exceptions

```python
import pytest

def test_raises_exception():
    """Test custom exceptions."""
    with pytest.raises(ValueError):
        raise ValueError("Test error")
```

## 🎯 Testing Best Practices

### 1. Test Naming
```python
# ✅ Good
def test_check_book_database_returns_results():
    pass

# ❌ Bad
def test_function():
    pass
```

### 2. Arrange-Act-Assert Pattern
```python
def test_example():
    # Arrange: Prepare test data
    input_data = "gatsby"
    
    # Act: Perform the action
    result = check_book_database(input_data)
    
    # Assert: Verify the result
    assert "gatsby" in result.lower() or result == "No results found"
```

### 3. One Test, One Thing
```python
# ✅ Good: Tests one thing
def test_add_book_success():
    result = manage_reading_list("add", "Test Book")
    assert "added" in result.lower()

# ❌ Bad: Tests multiple things
def test_reading_list():
    # Add test
    result1 = manage_reading_list("add", "Book")
    # Remove test
    result2 = manage_reading_list("remove", "Book")
    # List test
    result3 = manage_reading_list("list")
```

### 4. Clear Assertion Messages
```python
# ✅ Good
assert len(books) > 0, "Book list cannot be empty"

# ❌ Bad
assert len(books) > 0
```

## 🐛 Debugging Tests

### Use Print Debugging
```bash
pytest -s  # Show print output
```

### Debug with Pdb
```python
def test_example():
    import pdb; pdb.set_trace()  # Breakpoint
    result = some_function()
```

### Run Specific Tests
```bash
pytest tests/test_graph.py::TestCreateGraph::test_create_graph_returns_graph -vv -s
```

## 📊 Coverage Goals

- **Minimum Coverage**: 70%
- **Ideal Coverage**: 85%+
- **Excluded**:
  - `__init__.py` files
  - Mock objects
  - Test fixtures

View coverage report:
```bash
pytest --cov=src --cov-report=html
open htmlcov/index.html  # macOS
start htmlcov\index.html  # Windows
```

## 🚨 Common Issues and Solutions

### Issue: "ModuleNotFoundError: No module named 'src'"
**Solution**: Run `pytest` from the project root directory.

### Issue: "Fixture 'mock_env_vars' not found"
**Solution**: Make sure `conftest.py` is in the `tests/` folder.

### Issue: Tests fail randomly
**Solution**: Ensure tests are independent and don't rely on execution order.

```bash
pytest --random-order  # Test in random order
```

## 🔗 Useful Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [unittest.mock Guide](https://docs.python.org/3/library/unittest.mock.html)
- [Pytest Fixtures](https://docs.pytest.org/en/latest/fixture.html)

## 📋 Test Checklist

When adding a new feature:

- [ ] Unit tests written
- [ ] Mocks set up correctly
- [ ] Fixtures are reusable
- [ ] Coverage ≥ 70%
- [ ] All tests pass (green)
- [ ] Code follows PEP 8
- [ ] Docstrings updated

---

**Happy Testing! 🧪**