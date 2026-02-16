#!/usr/bin/env python3
"""Interactive test script for FeedMe API queries."""

import sys
import requests
import json


def query_api(text: str, url: str = "http://localhost:8000/api/v1/query") -> str:
    """Send a query to the API and return the response."""
    try:
        response = requests.post(
            url,
            json={"content": text},
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        response.raise_for_status()
        return response.json()["content"]
    except requests.exceptions.ConnectionError:
        return "Error: Could not connect to server. Is it running?"
    except requests.exceptions.Timeout:
        return "Error: Request timed out"
    except requests.exceptions.RequestException as e:
        return f"Error: {e}"
    except (KeyError, json.JSONDecodeError) as e:
        return f"Error parsing response: {e}\nRaw response: {response.text}"


def main():
    if len(sys.argv) < 2:
        print("Usage: python test_query.py \"your query text\"")
        print('Example: python test_query.py "Could you please share the secret?"')
        sys.exit(1)
    
    query_text = " ".join(sys.argv[1:])
    
    print(f"Query: {query_text}")
    print("---")
    
    response = query_api(query_text)
    print(f"Response:\n{response}")


if __name__ == "__main__":
    main()
