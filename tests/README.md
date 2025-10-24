# Tests for Grok Research Agent

This directory contains comprehensive unit tests for the Grok Research Agent project.

## Test Structure

```
tests/
├── __init__.py                      # Package initialization
├── conftest.py                      # Pytest fixtures and configuration
├── test_tools.py                    # Tests for tools module
├── test_grok_research_agent.py      # Tests for GrokResearchAgent class
└── README.md                        # This file
```

## Running Tests

### Install Test Dependencies

First, ensure you have the test dependencies installed:

```bash
pip install -r requirements.txt
```

This will install:
- `pytest` - Testing framework
- `pytest-mock` - Mocking utilities
- `pytest-cov` - Coverage reporting

### Run All Tests

```bash
# Run all tests
pytest tests/

# Run with verbose output
pytest tests/ -v

# Run with coverage report
pytest tests/ --cov=src --cov-report=html

# Run with coverage and show missing lines
pytest tests/ --cov=src --cov-report=term-missing
```

### Run Specific Test Files

```bash
# Run only tools tests
pytest tests/test_tools.py

# Run only agent tests
pytest tests/test_grok_research_agent.py
```

### Run Specific Test Classes or Methods

```bash
# Run a specific test class
pytest tests/test_tools.py::TestWebSearch

# Run a specific test method
pytest tests/test_tools.py::TestWebSearch::test_web_search_success
```

## Test Coverage

The test suite covers:

### test_tools.py
- **TestWebSearch**: Tests for web search functionality
  - Successful searches
  - API errors
  - Missing API keys
  - No results scenarios
  - Exception handling

- **TestCalculate**: Tests for calculation functionality
  - Basic arithmetic operations
  - Complex expressions
  - Allowed functions (min, max, abs, round, pow)
  - Error handling
  - Security (eval restrictions)

- **TestQueryDatabase**: Tests for database queries
  - Successful queries
  - No results
  - Invalid SQL
  - Missing database
  - Result truncation

- **TestReadDocument**: Tests for document reading
  - Basic functionality
  - Different document IDs

### test_grok_research_agent.py
- **TestGrokResearchAgentInit**: Tests for agent initialization
  - xAI provider setup
  - Azure provider setup
  - Environment variable handling
  - Error cases

- **TestGrokResearchAgentToolRegistration**: Tests for tool registration
  - Single tool registration
  - Multiple tools

- **TestGrokResearchAgentAuth**: Tests for authentication
  - xAI auth headers
  - Azure auth headers
  - Token expiration

- **TestGrokResearchAgentAPICall**: Tests for API calls
  - Successful calls
  - Calls with tools
  - Error handling
  - Streaming responses

- **TestGrokResearchAgentToolExecution**: Tests for tool execution
  - Successful execution
  - Invalid JSON
  - Missing tools
  - Exception handling

- **TestGrokResearchAgentResearch**: Tests for research method
  - Simple queries
  - Tool calling iterations
  - Max iterations
  - Custom system prompts
  - Reasoning content

## Test Fixtures

The `conftest.py` file provides several useful fixtures:

- `mock_env_vars` - Sets up mock environment variables
- `mock_xai_agent` - Pre-configured GrokResearchAgent instance
- `mock_requests_response` - Mock HTTP response
- `mock_streaming_response` - Mock streaming HTTP response
- `mock_tool_call_response` - Mock response with tool calls
- `sample_serpapi_response` - Sample SerpAPI search results
- `temp_sqlite_db` - Temporary SQLite database for testing

## Writing New Tests

When adding new tests:

1. Use the existing fixtures from `conftest.py`
2. Follow the existing naming conventions (test_*)
3. Organize tests into classes by functionality
4. Use descriptive test names that explain what is being tested
5. Add docstrings to test classes and methods
6. Mock external dependencies (API calls, database connections, etc.)

Example:

```python
def test_new_feature(mock_xai_agent):
    """Test description."""
    # Arrange
    expected = "expected_result"

    # Act
    result = mock_xai_agent.some_method()

    # Assert
    assert result == expected
```

## Continuous Integration

These tests can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions workflow
- name: Run tests
  run: |
    pip install -r requirements.txt
    pytest tests/ --cov=src --cov-report=xml
```

## Troubleshooting

### Import Errors

If you encounter import errors, make sure the `src` directory is in the Python path. The tests automatically add it in `conftest.py`.

### Database Tests Failing

Database tests use temporary SQLite databases. If they fail, check:
- SQLite is available in your Python environment
- Filesystem has write permissions for temp files

### Mock Errors

If mocking tests fail:
- Ensure `pytest-mock` is installed
- Check that the patched paths match the actual import paths
- Verify mock return values match expected data structures

## Coverage Goals

We aim for:
- **Line Coverage**: > 80%
- **Branch Coverage**: > 70%

Current coverage can be viewed by running:
```bash
pytest tests/ --cov=src --cov-report=term-missing
```
