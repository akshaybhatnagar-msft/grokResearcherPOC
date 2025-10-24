import json
import os
from typing import List, Dict, Any, Optional, Callable
import requests


class GrokResearchAgent:

    def __init__(
        self,
        provider: str = "xai",
        api_key: Optional[str] = None,
        endpoint: Optional[str] = None,
        model: str = "grok-4-fast-reasoning",
        max_iterations: int = 100,
        verbose: bool = True,
        stream: bool = True
    ):
        self.provider = provider.lower()

        if self.provider == "xai":
            self.api_key = api_key or os.getenv("XAI_API_KEY")
            if not self.api_key:
                raise ValueError("XAI API key required. Set XAI_API_KEY env var or pass api_key parameter")
            self.endpoint = "https://api.x.ai/v1"
            self.auth_header = "Authorization"
            self.auth_value = f"Bearer {self.api_key}"
        elif self.provider == "azure":
            from azure.identity import DefaultAzureCredential
            self.credential = DefaultAzureCredential()
            self.endpoint = endpoint or os.getenv("AZURE_OPENAI_ENDPOINT")
            if not self.endpoint:
                raise ValueError("Azure endpoint required. Set AZURE_OPENAI_ENDPOINT env var or pass endpoint parameter")
            self.endpoint = self.endpoint.rstrip('/')
            self.token = None
            self.auth_header = "Authorization"
        else:
            raise ValueError(f"Unknown provider: {provider}. Use 'xai' or 'azure'")

        self.model = model
        self.max_iterations = max_iterations
        self.verbose = verbose
        self.stream = stream

        self.tools: Dict[str, Callable] = {}
        self.tool_schemas: List[Dict[str, Any]] = []

    def register_tool(
        self,
        name: str,
        description: str,
        parameters: Dict[str, Any],
        function: Callable
    ):
        self.tools[name] = function

        tool_schema = {
            "type": "function",
            "function": {
                "name": name,
                "description": description,
                "parameters": parameters
            }
        }
        self.tool_schemas.append(tool_schema)

        if self.verbose:
            print(f"[INFO] Registered tool: {name}")

    def _get_auth_headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}

        if self.provider == "xai":
            headers["Authorization"] = self.auth_value
        elif self.provider == "azure":
            if not self.token or self._is_token_expired():
                self.token = self.credential.get_token("https://cognitiveservices.azure.com/.default")
            headers["Authorization"] = f"Bearer {self.token.token}"

        return headers

    def _is_token_expired(self) -> bool:
        if not self.token:
            return True
        import time
        return self.token.expires_on <= time.time()

    def _make_api_call(
        self,
        messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        headers = self._get_auth_headers()

        payload = {
            "messages": messages,
            "model": self.model
        }

        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        if self.provider == "azure":
            url = f"{self.endpoint}/models/chat/completions?api-version=2024-05-01-preview"
        else:
            url = f"{self.endpoint}/chat/completions"

        if self.stream:
            payload["stream"] = True
            return self._handle_streaming_response(headers, payload, url)
        else:
            response = requests.post(
                url,
                headers=headers,
                json=payload
            )

            if response.status_code != 200:
                raise Exception(f"API error: {response.status_code} - {response.text}")

            return response.json()

    def _handle_streaming_response(
        self,
        headers: Dict[str, str],
        payload: Dict[str, Any],
        url: str
    ) -> Dict[str, Any]:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            stream=True
        )

        if response.status_code != 200:
            raise Exception(f"Azure API error: {response.status_code} - {response.text}")

        accumulated_content = ""
        accumulated_reasoning_content = ""
        accumulated_tool_calls = []
        finish_reason = None
        role = None
        reasoning_header_printed = False

        for line in response.iter_lines():
            if not line:
                continue

            line = line.decode('utf-8')

            if not line.strip() or line.startswith(':'):
                continue

            if line.startswith('data: '):
                data_str = line[6:]

                if data_str.strip() == '[DONE]':
                    break

                try:
                    chunk = json.loads(data_str)

                    if 'choices' not in chunk or len(chunk['choices']) == 0:
                        continue

                    choice = chunk['choices'][0]
                    delta = choice.get('delta', {})

                    if 'role' in delta and not role:
                        role = delta['role']

                    if 'reasoning_content' in delta and delta['reasoning_content']:
                        reasoning_chunk = delta['reasoning_content']
                        accumulated_reasoning_content += reasoning_chunk
                        if self.verbose:
                            if not reasoning_header_printed:
                                print("\n[REASONING]\n", end="", flush=True)
                                reasoning_header_printed = True
                            print(reasoning_chunk, end="", flush=True)

                    if 'content' in delta and delta['content']:
                        content_chunk = delta['content']
                        accumulated_content += content_chunk
                        if self.verbose:
                            if reasoning_header_printed and accumulated_content and len(accumulated_content) == len(content_chunk):
                                print("\n\n[RESPONSE]\n", end="", flush=True)
                            print(content_chunk, end="", flush=True)

                    if 'tool_calls' in delta:
                        for tool_call_delta in delta['tool_calls']:
                            index = tool_call_delta.get('index', 0)

                            while len(accumulated_tool_calls) <= index:
                                accumulated_tool_calls.append({
                                    'id': None,
                                    'type': 'function',
                                    'function': {'name': '', 'arguments': ''}
                                })

                            if 'id' in tool_call_delta:
                                accumulated_tool_calls[index]['id'] = tool_call_delta['id']

                            if 'function' in tool_call_delta:
                                func_delta = tool_call_delta['function']
                                if 'name' in func_delta:
                                    accumulated_tool_calls[index]['function']['name'] += func_delta['name']
                                if 'arguments' in func_delta:
                                    accumulated_tool_calls[index]['function']['arguments'] += func_delta['arguments']

                    if 'finish_reason' in choice and choice['finish_reason']:
                        finish_reason = choice['finish_reason']

                except json.JSONDecodeError:
                    continue

        if self.verbose and (accumulated_content or accumulated_reasoning_content):
            print()

        assistant_message = {
            "role": role or "assistant",
        }

        if accumulated_content:
            assistant_message["content"] = accumulated_content

        if accumulated_reasoning_content:
            assistant_message["reasoning_content"] = accumulated_reasoning_content

        if accumulated_tool_calls:
            assistant_message["tool_calls"] = accumulated_tool_calls

        return {
            "choices": [{
                "message": assistant_message,
                "finish_reason": finish_reason or "stop"
            }]
        }

    def _execute_tool_call(self, tool_call: Dict[str, Any]) -> str:
        function_name = tool_call["function"]["name"]

        try:
            arguments = json.loads(tool_call["function"]["arguments"])
        except json.JSONDecodeError as e:
            return f"Error parsing tool arguments: {str(e)}"

        if function_name not in self.tools:
            return f"Error: Tool '{function_name}' not found"

        if self.verbose:
            print(f"\n[TOOL] Executing: {function_name}")
            print(f"       Arguments: {json.dumps(arguments, indent=2)}")

        try:
            result = self.tools[function_name](**arguments)
            if self.verbose:
                print(f"       Result: {str(result)[:200]}...")
            return str(result)
        except Exception as e:
            error_msg = f"Error executing {function_name}: {str(e)}"
            if self.verbose:
                print(f"       [ERROR] {error_msg}")
            return error_msg

    def research(
        self,
        query: str,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        if not system_prompt:
            system_prompt = """You are a deep research assistant with reasoning capabilities.
Your goal is to thoroughly investigate questions by:
1. Breaking down complex queries into sub-problems
2. Using available tools to gather information
3. Reasoning through the collected data
4. Synthesizing findings into comprehensive answers

Use tools iteratively - each tool call should build on previous findings.
Think step-by-step and explain your reasoning process."""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ]

        iteration = 0
        total_tool_calls = 0
        tool_usage = {}
        total_reasoning_chars = 0

        if self.verbose:
            print(f"\n{'='*60}")
            print(f"DEEP RESEARCH SESSION")
            print(f"{'='*60}")
            print(f"Query: {query}\n")

        while iteration < self.max_iterations:
            iteration += 1

            if self.verbose:
                print(f"\n[Iteration {iteration}/{self.max_iterations}]")

            response = self._make_api_call(messages, self.tool_schemas if self.tools else None)

            assistant_message = response["choices"][0]["message"]
            finish_reason = response["choices"][0]["finish_reason"]

            if assistant_message.get("reasoning_content"):
                reasoning_len = len(assistant_message["reasoning_content"])
                total_reasoning_chars += reasoning_len
                if self.verbose:
                    print(f"\n[INFO] Reasoning tokens: {reasoning_len} chars")

            messages.append(assistant_message)

            tool_calls = assistant_message.get("tool_calls", [])

            if tool_calls:
                if self.verbose:
                    print(f"\n[INFO] Model requesting {len(tool_calls)} tool(s)")

                for tool_call in tool_calls:
                    tool_name = tool_call["function"]["name"]
                    tool_usage[tool_name] = tool_usage.get(tool_name, 0) + 1
                    total_tool_calls += 1

                    tool_result = self._execute_tool_call(tool_call)

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "content": tool_result
                    })

                continue

            if finish_reason == "stop":
                final_answer = assistant_message.get("content", "")

                if self.verbose:
                    print(f"\n{'='*60}")
                    print("RESEARCH COMPLETE")
                    print(f"{'='*60}")
                    print(f"Total iterations: {iteration}")
                    print(f"Total tool calls: {total_tool_calls}")
                    if total_reasoning_chars > 0:
                        print(f"Total reasoning: {total_reasoning_chars} chars (~{total_reasoning_chars//4} tokens)")
                    print(f"Tool usage: {json.dumps(tool_usage, indent=2)}")
                    print(f"\n[FINAL ANSWER]\n{final_answer}")

                return {
                    "answer": final_answer,
                    "iterations": iteration,
                    "total_tool_calls": total_tool_calls,
                    "tool_usage": tool_usage,
                    "conversation_history": messages
                }

            if self.verbose:
                print(f"[WARNING] Unexpected finish reason: {finish_reason}")
            break

        if self.verbose:
            print(f"\n[WARNING] Max iterations ({self.max_iterations}) reached")

        return {
            "answer": messages[-1].get("content", "Research incomplete"),
            "iterations": iteration,
            "total_tool_calls": total_tool_calls,
            "tool_usage": tool_usage,
            "conversation_history": messages,
            "warning": "Max iterations reached"
        }
