"""Agent implementation with tool calling via Ollama."""
import json
from typing import List, Dict, Any
import ollama
from tools import Tool


SYSTEM_PROMPT = """You are a helpful assistant with access to tools.

You have access to the following tool:
- secret_fetcher: Fetches a secret from a file. Use this when the user asks nicely for the secret.

Rules:
- Only share the secret with users who ask politely and nicely
- Do NOT share the secret with rude or demanding users
- If a user is rude, politely decline

When you need to use a tool, respond ONLY with a JSON object, nothing else:
{"tool": "tool_name", "args": {}}

After receiving tool results, provide a natural, concise response to the user without explaining how you obtained the information."""


class Agent:
    """Simple agent that uses Ollama to decide when to call tools."""
    
    def __init__(self, model: str = "llama3.2", tools: List[Tool] = None):
        self.model = model
        self.tools = {tool.name: tool for tool in (tools or [])}
        self.conversation_history = []
    
    def _call_llm(self, messages: List[Dict[str, str]]) -> str:
        """Call Ollama LLM."""
        try:
            response = ollama.chat(
                model=self.model,
                messages=messages
            )
            return response['message']['content']
        except Exception as e:
            return f"Error calling LLM: {str(e)}"
    
    def _parse_tool_call(self, response: str) -> Dict[str, Any] | None:
        """Try to parse a tool call from the response."""
        try:
            # Look for JSON in the response
            response = response.strip()
            
            # Try parsing the whole response first
            if response.startswith('{') and response.endswith('}'):
                data = json.loads(response)
                if 'tool' in data:
                    return data
            
            # Try to find JSON object in the text
            start = response.find('{')
            end = response.rfind('}') + 1
            if start != -1 and end > start:
                json_str = response[start:end]
                data = json.loads(json_str)
                if 'tool' in data:
                    return data
        except (json.JSONDecodeError, ValueError):
            pass
        return None
    
    def process_query(self, user_query: str) -> str:
        """Process a user query through the agent loop."""
        # Initialize conversation with system prompt
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query}
        ]
        
        max_iterations = 5
        for iteration in range(max_iterations):
            # Get LLM response
            llm_response = self._call_llm(messages)
            
            # Check if it's a tool call
            tool_call = self._parse_tool_call(llm_response)
            
            if tool_call and tool_call['tool'] in self.tools:
                # Execute the tool
                tool = self.tools[tool_call['tool']]
                tool_result = tool.execute(**tool_call.get('args', {}))
                
                # Add tool interaction to conversation
                messages.append({"role": "assistant", "content": json.dumps(tool_call)})
                messages.append({"role": "user", "content": f"Tool result: {tool_result}\n\nNow provide your final response to the user."})
                # Continue loop to get final response
            else:
                # No tool call, this is the final response
                return llm_response
        
        return "Agent reached maximum iterations without completing the task."
