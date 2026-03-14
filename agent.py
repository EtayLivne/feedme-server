"""Agent implementation with tool calling via Ollama."""
import json
from typing import List, Dict, Any
import ollama
from tools import Tool


class Agent:
    """Simple agent that uses Ollama to decide when to call tools."""
    
    def __init__(self, model: str = "llama3.2", tools: List[Tool] = None, system_prompt: str = None):
        self.model = model
        self.tools = {tool.name: tool for tool in (tools or [])}
        self.system_prompt = system_prompt or "You are a helpful assistant."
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
    
    def _execute_tool_call_and_append_results_to_messages(self, tool_call: Dict[str, Any], messages: List[Dict[str, str]]):
        tool_name = tool_call.get('tool', "")
        if tool_name in self.tools:
            tool_args = tool_call.get('args', {})
            tool_result = self.tools[tool_name].execute(**tool_args)
            
            # Add tool interaction to conversation
            messages.append({"role": "assistant", "content": json.dumps(tool_call)})
            messages.append({"role": "user", "content": f"Tool result: {tool_result}\n\nNow use results to provide answer to user or make new tool calls if needed."})
        else:
            messages.append({"role": "assistant", "content": f"Error: Unknown tool '{tool_name}' requested."})


    def process_query(self, user_query: str) -> str:
        """Process a user query through the agent loop."""
        # Initialize conversation with system prompt
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_query}
        ]
        
        max_iterations = 5
        for iteration in range(max_iterations):
            # Get LLM response
            llm_response = self._call_llm(messages)
            
            tool_call = self._parse_tool_call(llm_response)
            if tool_call:
                self._execute_tool_call_and_append_results_to_messages(tool_call, messages)
            else:
                # No tool call, this is the final response
                return llm_response
        
        return "Agent reached maximum iterations without completing the task."