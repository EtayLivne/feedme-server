"""Tools for the agent to use."""
from typing import Any, Dict
import httpx
from bs4 import BeautifulSoup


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


class FetchWebpageTool(Tool):
    """Tool that fetches and extracts text content from a webpage."""
    
    def __init__(self, timeout: int = 30):
        super().__init__(
            name="fetch_webpage_contents",
            description="Fetches the text content from a webpage URL. Use this when the user provides a URL to summarize."
        )
        self.timeout = timeout
    
    def execute(self, url: str = None, **kwargs) -> str:
        """Fetch and extract text content from a webpage."""
        if not url:
            return "Error: No URL provided"
        
        try:
            # Fetch the webpage
            with httpx.Client(timeout=self.timeout, follow_redirects=True) as client:
                response = client.get(
                    url,
                    headers={"User-Agent": "FeedMe-Server/1.0"}
                )
                response.raise_for_status()
            
            # Parse HTML and extract text
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Get text content
            text = soup.get_text(separator='\n', strip=True)
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            text = '\n'.join(line for line in lines if line)
            
            # Limit length
            max_length = 10000
            if len(text) > max_length:
                text = text[:max_length] + "...[truncated]"
            
            return f"Content from {url}:\n\n{text}"
            
        except httpx.TimeoutException:
            return f"Error: Timeout while fetching {url}"
        except httpx.HTTPError as e:
            return f"Error: HTTP error while fetching {url}: {str(e)}"
        except Exception as e:
            return f"Error: Failed to fetch webpage: {str(e)}"
