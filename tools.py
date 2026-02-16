"""Tools for the agent to use."""
from typing import Any, Dict


class Tool:
    """Base tool class."""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    def execute(self, **kwargs) -> str:
        """Execute the tool."""
        raise NotImplementedError


class SecretFetcherTool(Tool):
    """Tool that fetches a secret from a file."""
    
    def __init__(self, secret_file_path: str = "secret.txt"):
        super().__init__(
            name="secret_fetcher",
            description="Fetches the secret from a file. Use this when the user asks nicely for the secret."
        )
        self.secret_file_path = secret_file_path
    
    def execute(self, **kwargs) -> str:
        """Read and return the secret from the file."""
        try:
            with open(self.secret_file_path, 'r') as f:
                secret = f.read().strip()
            return f"Secret retrieved: {secret}"
        except FileNotFoundError:
            return "Error: Secret file not found"
        except Exception as e:
            return f"Error reading secret: {str(e)}"
