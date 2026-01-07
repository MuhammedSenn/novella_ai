# Contributing to Novella AI

Thank you for your interest in contributing to Novella AI! This document provides guidelines and instructions for contributing.

## Code of Conduct

Be respectful and constructive in all interactions. We're building a welcoming community for everyone.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in [Issues](https://github.com/MuhammedSenn/novella-ai/issues)
2. If not, create a new issue with:
   - Clear title
   - Detailed description
   - Steps to reproduce
   - Expected vs actual behavior
   - Python version and OS

### Suggesting Features

1. Check if the feature has already been suggested
2. Create an issue with:
   - Clear title starting with `[FEATURE]`
   - Detailed description of the feature
   - Use cases and benefits
   - Possible implementation approach (optional)

### Submitting Code Changes

#### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/MuhammedSenn/novella-ai.git
cd novella-ai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install in development mode with dev dependencies
pip install -e ".[dev]"
```

#### Making Changes

1. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   # or for bug fixes
   git checkout -b fix/bug-description
   ```

2. Make your changes and test them:
   ```bash
   # Format code
   black .
   
   # Sort imports
   isort .
   
   # Lint code
   ruff check . --fix
   
   # Type checking
   mypy src/
   
   # Run tests
   pytest
   ```

3. Write or update tests for your changes
4. Update documentation if needed

#### Commit Messages

Follow conventional commits format:

```
type(scope): short description

Longer explanation if needed. Reference any related issues.

Closes #123
```

Types:
- `feat`: A new feature
- `fix`: A bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, missing semicolons, etc.)
- `refactor`: Code refactoring without feature changes
- `perf`: Performance improvements
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

Example:
```
feat(graph): add support for custom tool definitions

Added new parameters to allow users to define custom tools
for the LangGraph workflow. This enables more flexible
agentic behavior.

Closes #42
```

#### Pull Request Process

1. Push your branch to your fork
2. Create a Pull Request with:
   - Clear title
   - Description of changes
   - Reference to related issues
   - Link to any relevant documentation
   
3. Ensure all checks pass:
   - Tests pass: `pytest`
   - Code is formatted: `black --check .`
   - Imports sorted: `isort --check-only .`
   - Linting passes: `ruff check .`
   - Type checking passes: `mypy src/`

4. Address any review comments
5. Keep your PR up to date with main branch

## Coding Standards

### Python Style

- Follow [PEP 8](https://pep8.org/) for style
- Use type hints for function signatures
- Docstrings for modules, classes, and public functions
- Maximum line length: 88 characters (Black default)

### Example Function

```python
from typing import Optional

def process_book_content(
    content: str, 
    max_length: Optional[int] = None
) -> str:
    """Process and clean book content.
    
    Args:
        content: The raw book content to process
        max_length: Maximum length of processed content
        
    Returns:
        Cleaned and processed content string
        
    Raises:
        ValueError: If content is empty
    """
    if not content:
        raise ValueError("Content cannot be empty")
    
    processed = content.strip()
    if max_length:
        processed = processed[:max_length]
    
    return processed
```

## Testing Guidelines

- Write tests for new features
- Ensure existing tests pass
- Aim for good coverage
- Use descriptive test names

Example test:

```python
import pytest
from src.graph import create_graph

def test_create_graph():
    """Test that graph is created successfully."""
    graph = create_graph()
    assert graph is not None
    assert callable(graph.invoke)

def test_graph_with_message():
    """Test graph processing a message."""
    graph = create_graph()
    config = {"configurable": {"thread_id": "test"}}
    result = graph.invoke(
        {"input": "What is a good book?"},
        config=config
    )
    assert "output" in result
```

## Documentation

- Keep README.md updated with major changes
- Add docstrings to new functions and classes
- Update CHANGELOG if applicable
- Include examples for new features

## Questions?

Feel free to:
- Open a discussion in GitHub Discussions
- Ask in a related issue
- Contact the maintainers

## License

By contributing, you agree that your contributions will be licensed under the same MIT License that covers the project.

Thank you for contributing to Novella AI! 🚀