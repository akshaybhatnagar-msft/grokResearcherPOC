"""Pytest configuration and fixtures for tests."""
import os
import sys
import pytest
from unittest.mock import Mock, MagicMock

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


@pytest.fixture
def mock_env_vars(monkeypatch):
    """Set up mock environment variables for testing."""
    monkeypatch.setenv("XAI_API_KEY", "test_xai_key_123")
    monkeypatch.setenv("SERPAPI_API_KEY", "test_serpapi_key_123")
    monkeypatch.setenv("AZURE_OPENAI_ENDPOINT", "https://test.openai.azure.com")


@pytest.fixture
def mock_xai_agent(mock_env_vars):
    """Create a GrokResearchAgent instance for xAI provider."""
    from grok_research_agent import GrokResearchAgent
    return GrokResearchAgent(
        provider="xai",
        api_key="test_xai_key_123",
        model="grok-4-fast-reasoning",
        max_iterations=10,
        verbose=False,
        stream=False
    )


@pytest.fixture
def mock_requests_response():
    """Create a mock requests response."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{
            "message": {
                "role": "assistant",
                "content": "Test response"
            },
            "finish_reason": "stop"
        }]
    }
    return mock_response


@pytest.fixture
def mock_streaming_response():
    """Create a mock streaming response."""
    mock_response = Mock()
    mock_response.status_code = 200

    # Simulate SSE data chunks
    chunks = [
        b'data: {"choices":[{"delta":{"role":"assistant"},"finish_reason":null}]}\n\n',
        b'data: {"choices":[{"delta":{"content":"Test "},"finish_reason":null}]}\n\n',
        b'data: {"choices":[{"delta":{"content":"response"},"finish_reason":null}]}\n\n',
        b'data: {"choices":[{"delta":{},"finish_reason":"stop"}]}\n\n',
        b'data: [DONE]\n\n'
    ]
    mock_response.iter_lines.return_value = chunks
    return mock_response


@pytest.fixture
def mock_tool_call_response():
    """Create a mock response with tool calls."""
    return {
        "choices": [{
            "message": {
                "role": "assistant",
                "tool_calls": [{
                    "id": "call_123",
                    "type": "function",
                    "function": {
                        "name": "calculate",
                        "arguments": '{"expression": "2 + 2"}'
                    }
                }]
            },
            "finish_reason": "tool_calls"
        }]
    }


@pytest.fixture
def sample_serpapi_response():
    """Sample SerpAPI response for testing."""
    return {
        "organic_results": [
            {
                "title": "Test Result 1",
                "snippet": "This is a test snippet",
                "link": "https://example.com/1"
            },
            {
                "title": "Test Result 2",
                "snippet": "Another test snippet",
                "link": "https://example.com/2"
            }
        ]
    }


@pytest.fixture
def temp_sqlite_db(tmp_path):
    """Create a temporary SQLite database for testing."""
    import sqlite3
    db_path = tmp_path / "test_northwind.db"

    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    # Create a simple test table
    cursor.execute("""
        CREATE TABLE Products (
            ProductID INTEGER PRIMARY KEY,
            ProductName TEXT,
            UnitPrice REAL
        )
    """)

    cursor.execute("""
        INSERT INTO Products (ProductID, ProductName, UnitPrice)
        VALUES (1, 'Test Product', 10.99)
    """)

    conn.commit()
    conn.close()

    return str(db_path)
