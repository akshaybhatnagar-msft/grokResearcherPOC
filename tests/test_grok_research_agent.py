"""Tests for GrokResearchAgent class."""
import os
import sys
import pytest
from unittest.mock import Mock, patch, MagicMock, call
import json

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from grok_research_agent import GrokResearchAgent


class TestGrokResearchAgentInit:
    """Tests for GrokResearchAgent initialization."""

    def test_init_xai_provider_with_api_key(self):
        """Test initialization with xAI provider and API key."""
        agent = GrokResearchAgent(
            provider="xai",
            api_key="test_key_123",
            model="grok-4-fast-reasoning"
        )

        assert agent.provider == "xai"
        assert agent.api_key == "test_key_123"
        assert agent.endpoint == "https://api.x.ai/v1"
        assert agent.model == "grok-4-fast-reasoning"

    def test_init_xai_provider_with_env_var(self, mock_env_vars):
        """Test initialization with xAI provider using environment variable."""
        agent = GrokResearchAgent(provider="xai")

        assert agent.provider == "xai"
        assert agent.api_key == "test_xai_key_123"

    def test_init_xai_provider_no_api_key(self, monkeypatch):
        """Test initialization with xAI provider without API key."""
        monkeypatch.delenv("XAI_API_KEY", raising=False)

        with pytest.raises(ValueError, match="XAI API key required"):
            GrokResearchAgent(provider="xai")

    @patch('grok_research_agent.DefaultAzureCredential')
    def test_init_azure_provider_with_endpoint(self, mock_credential, monkeypatch):
        """Test initialization with Azure provider."""
        monkeypatch.setenv("AZURE_OPENAI_ENDPOINT", "https://test.openai.azure.com")

        agent = GrokResearchAgent(
            provider="azure",
            endpoint="https://test.openai.azure.com"
        )

        assert agent.provider == "azure"
        assert agent.endpoint == "https://test.openai.azure.com"
        mock_credential.assert_called_once()

    @patch('grok_research_agent.DefaultAzureCredential')
    def test_init_azure_provider_no_endpoint(self, mock_credential, monkeypatch):
        """Test initialization with Azure provider without endpoint."""
        monkeypatch.delenv("AZURE_OPENAI_ENDPOINT", raising=False)

        with pytest.raises(ValueError, match="Azure endpoint required"):
            GrokResearchAgent(provider="azure")

    def test_init_invalid_provider(self):
        """Test initialization with invalid provider."""
        with pytest.raises(ValueError, match="Unknown provider"):
            GrokResearchAgent(provider="invalid_provider", api_key="test")

    def test_init_default_parameters(self, mock_env_vars):
        """Test initialization with default parameters."""
        agent = GrokResearchAgent(provider="xai")

        assert agent.max_iterations == 100
        assert agent.verbose is True
        assert agent.stream is True
        assert agent.tools == {}
        assert agent.tool_schemas == []


class TestGrokResearchAgentToolRegistration:
    """Tests for tool registration."""

    def test_register_tool(self, mock_xai_agent):
        """Test registering a tool."""
        def mock_tool(param1: str):
            return f"Result: {param1}"

        mock_xai_agent.register_tool(
            name="test_tool",
            description="A test tool",
            parameters={
                "type": "object",
                "properties": {
                    "param1": {"type": "string"}
                },
                "required": ["param1"]
            },
            function=mock_tool
        )

        assert "test_tool" in mock_xai_agent.tools
        assert len(mock_xai_agent.tool_schemas) == 1
        assert mock_xai_agent.tool_schemas[0]["function"]["name"] == "test_tool"

    def test_register_multiple_tools(self, mock_xai_agent):
        """Test registering multiple tools."""
        def tool1():
            return "Tool 1"

        def tool2():
            return "Tool 2"

        mock_xai_agent.register_tool(
            name="tool1",
            description="First tool",
            parameters={"type": "object", "properties": {}},
            function=tool1
        )

        mock_xai_agent.register_tool(
            name="tool2",
            description="Second tool",
            parameters={"type": "object", "properties": {}},
            function=tool2
        )

        assert len(mock_xai_agent.tools) == 2
        assert len(mock_xai_agent.tool_schemas) == 2


class TestGrokResearchAgentAuth:
    """Tests for authentication methods."""

    def test_get_auth_headers_xai(self, mock_xai_agent):
        """Test getting auth headers for xAI provider."""
        headers = mock_xai_agent._get_auth_headers()

        assert "Authorization" in headers
        assert headers["Authorization"] == "Bearer test_xai_key_123"
        assert headers["Content-Type"] == "application/json"

    @patch('grok_research_agent.DefaultAzureCredential')
    def test_get_auth_headers_azure(self, mock_credential, mock_env_vars):
        """Test getting auth headers for Azure provider."""
        mock_token = Mock()
        mock_token.token = "test_azure_token"
        mock_token.expires_on = 9999999999

        mock_credential_instance = Mock()
        mock_credential_instance.get_token.return_value = mock_token
        mock_credential.return_value = mock_credential_instance

        agent = GrokResearchAgent(
            provider="azure",
            endpoint="https://test.openai.azure.com"
        )

        headers = agent._get_auth_headers()

        assert "Authorization" in headers
        assert headers["Authorization"] == "Bearer test_azure_token"
        assert headers["Content-Type"] == "application/json"

    @patch('grok_research_agent.DefaultAzureCredential')
    def test_is_token_expired(self, mock_credential, mock_env_vars):
        """Test token expiration check."""
        mock_token = Mock()
        mock_token.expires_on = 0  # Expired

        mock_credential_instance = Mock()
        mock_credential_instance.get_token.return_value = mock_token
        mock_credential.return_value = mock_credential_instance

        agent = GrokResearchAgent(
            provider="azure",
            endpoint="https://test.openai.azure.com"
        )

        agent.token = mock_token
        assert agent._is_token_expired() is True

        # Test with non-expired token
        mock_token.expires_on = 9999999999
        assert agent._is_token_expired() is False


class TestGrokResearchAgentAPICall:
    """Tests for API call methods."""

    @patch('grok_research_agent.requests.post')
    def test_make_api_call_success(self, mock_post, mock_xai_agent, mock_requests_response):
        """Test successful API call."""
        mock_post.return_value = mock_requests_response

        messages = [{"role": "user", "content": "Hello"}]
        response = mock_xai_agent._make_api_call(messages)

        assert response["choices"][0]["message"]["content"] == "Test response"
        mock_post.assert_called_once()

    @patch('grok_research_agent.requests.post')
    def test_make_api_call_with_tools(self, mock_post, mock_xai_agent, mock_requests_response):
        """Test API call with tools."""
        mock_post.return_value = mock_requests_response

        tools = [{"type": "function", "function": {"name": "test_tool"}}]
        messages = [{"role": "user", "content": "Hello"}]

        response = mock_xai_agent._make_api_call(messages, tools)

        # Check that tools were included in the payload
        call_args = mock_post.call_args
        payload = call_args[1]["json"]
        assert "tools" in payload
        assert payload["tool_choice"] == "auto"

    @patch('grok_research_agent.requests.post')
    def test_make_api_call_error(self, mock_post, mock_xai_agent):
        """Test API call with error response."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.text = "Internal server error"
        mock_post.return_value = mock_response

        messages = [{"role": "user", "content": "Hello"}]

        with pytest.raises(Exception, match="API error: 500"):
            mock_xai_agent._make_api_call(messages)

    @patch('grok_research_agent.requests.post')
    def test_handle_streaming_response(self, mock_post, mock_xai_agent, mock_streaming_response):
        """Test handling streaming response."""
        mock_post.return_value = mock_streaming_response

        mock_xai_agent.stream = True
        messages = [{"role": "user", "content": "Hello"}]

        response = mock_xai_agent._make_api_call(messages)

        assert response["choices"][0]["message"]["content"] == "Test response"
        assert response["choices"][0]["finish_reason"] == "stop"


class TestGrokResearchAgentToolExecution:
    """Tests for tool execution."""

    def test_execute_tool_call_success(self, mock_xai_agent):
        """Test successful tool execution."""
        def mock_tool(param: str):
            return f"Processed: {param}"

        mock_xai_agent.tools["test_tool"] = mock_tool

        tool_call = {
            "function": {
                "name": "test_tool",
                "arguments": '{"param": "test_value"}'
            }
        }

        result = mock_xai_agent._execute_tool_call(tool_call)
        assert result == "Processed: test_value"

    def test_execute_tool_call_invalid_json(self, mock_xai_agent):
        """Test tool execution with invalid JSON arguments."""
        tool_call = {
            "function": {
                "name": "test_tool",
                "arguments": "invalid json"
            }
        }

        result = mock_xai_agent._execute_tool_call(tool_call)
        assert "Error parsing tool arguments" in result

    def test_execute_tool_call_tool_not_found(self, mock_xai_agent):
        """Test tool execution when tool is not registered."""
        tool_call = {
            "function": {
                "name": "nonexistent_tool",
                "arguments": '{"param": "test"}'
            }
        }

        result = mock_xai_agent._execute_tool_call(tool_call)
        assert "Tool 'nonexistent_tool' not found" in result

    def test_execute_tool_call_exception(self, mock_xai_agent):
        """Test tool execution with exception."""
        def failing_tool():
            raise Exception("Tool failed")

        mock_xai_agent.tools["failing_tool"] = failing_tool

        tool_call = {
            "function": {
                "name": "failing_tool",
                "arguments": '{}'
            }
        }

        result = mock_xai_agent._execute_tool_call(tool_call)
        assert "Error executing failing_tool" in result
        assert "Tool failed" in result


class TestGrokResearchAgentResearch:
    """Tests for research method."""

    @patch('grok_research_agent.requests.post')
    def test_research_simple_query(self, mock_post, mock_xai_agent, mock_requests_response):
        """Test research with simple query."""
        mock_post.return_value = mock_requests_response

        result = mock_xai_agent.research("What is AI?")

        assert "answer" in result
        assert result["answer"] == "Test response"
        assert result["iterations"] == 1
        assert result["total_tool_calls"] == 0

    @patch('grok_research_agent.requests.post')
    def test_research_with_tool_calls(self, mock_post, mock_xai_agent):
        """Test research with tool calls."""
        # First response with tool call
        tool_call_response = Mock()
        tool_call_response.status_code = 200
        tool_call_response.json.return_value = {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "tool_calls": [{
                        "id": "call_123",
                        "type": "function",
                        "function": {
                            "name": "test_tool",
                            "arguments": '{"param": "test"}'
                        }
                    }]
                },
                "finish_reason": "tool_calls"
            }]
        }

        # Second response with final answer
        final_response = Mock()
        final_response.status_code = 200
        final_response.json.return_value = {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": "Final answer"
                },
                "finish_reason": "stop"
            }]
        }

        mock_post.side_effect = [tool_call_response, final_response]

        # Register a test tool
        def test_tool(param: str):
            return f"Tool result for {param}"

        mock_xai_agent.register_tool(
            name="test_tool",
            description="Test tool",
            parameters={"type": "object", "properties": {"param": {"type": "string"}}},
            function=test_tool
        )

        result = mock_xai_agent.research("Test query")

        assert result["answer"] == "Final answer"
        assert result["total_tool_calls"] == 1
        assert result["iterations"] == 2

    @patch('grok_research_agent.requests.post')
    def test_research_max_iterations(self, mock_post, mock_xai_agent):
        """Test research hitting max iterations."""
        # Always return tool calls to trigger max iterations
        tool_call_response = Mock()
        tool_call_response.status_code = 200
        tool_call_response.json.return_value = {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "tool_calls": [{
                        "id": "call_123",
                        "type": "function",
                        "function": {
                            "name": "test_tool",
                            "arguments": '{"param": "test"}'
                        }
                    }]
                },
                "finish_reason": "tool_calls"
            }]
        }

        mock_post.return_value = tool_call_response

        def test_tool(param: str):
            return "Tool result"

        mock_xai_agent.register_tool(
            name="test_tool",
            description="Test tool",
            parameters={"type": "object", "properties": {"param": {"type": "string"}}},
            function=test_tool
        )

        result = mock_xai_agent.research("Test query")

        assert result["iterations"] == mock_xai_agent.max_iterations
        assert "warning" in result
        assert result["warning"] == "Max iterations reached"

    @patch('grok_research_agent.requests.post')
    def test_research_with_custom_system_prompt(self, mock_post, mock_xai_agent, mock_requests_response):
        """Test research with custom system prompt."""
        mock_post.return_value = mock_requests_response

        custom_prompt = "You are a helpful assistant specialized in mathematics."
        result = mock_xai_agent.research("Calculate 2+2", system_prompt=custom_prompt)

        # Check that custom system prompt was used
        call_args = mock_post.call_args
        payload = call_args[1]["json"]
        assert payload["messages"][0]["role"] == "system"
        assert payload["messages"][0]["content"] == custom_prompt

    @patch('grok_research_agent.requests.post')
    def test_research_with_reasoning_content(self, mock_post, mock_xai_agent):
        """Test research with reasoning content."""
        reasoning_response = Mock()
        reasoning_response.status_code = 200
        reasoning_response.json.return_value = {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": "Final answer",
                    "reasoning_content": "This is my reasoning process"
                },
                "finish_reason": "stop"
            }]
        }

        mock_post.return_value = reasoning_response

        result = mock_xai_agent.research("Test query")

        assert result["answer"] == "Final answer"
        # The conversation history should include reasoning content
        assert any("reasoning_content" in msg for msg in result["conversation_history"])
