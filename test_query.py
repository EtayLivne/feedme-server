#!/usr/bin/env python3
"""Test script for article summarization via FeedMe API."""

import sys
import requests
import json


def summarize_article(url: str, api_url: str = "http://localhost:8000/api/v1/query") -> str:
    """Send a URL to the API for summarization and return the response."""
    try:
        print(f"Fetching and summarizing: {url}")
        print("This may take a moment...")
        
        response = requests.post(
            api_url,
            json={"content": url, "mode": "file_summarizer"},
            headers={"Content-Type": "application/json"},
            timeout=120
        )
        response.raise_for_status()
        return response.json()["content"]
    except requests.exceptions.ConnectionError:
        return "Error: Could not connect to server. Is it running on http://localhost:8000?"
    except requests.exceptions.Timeout:
        return "Error: Request timed out. The webpage might be too large or slow to respond."
    except requests.exceptions.RequestException as e:
        return f"Error: {e}"
    except (KeyError, json.JSONDecodeError) as e:
        return f"Error parsing response: {e}\nRaw response: {response.text}"


def main():
    if len(sys.argv) < 2:
        print("Usage: python test_query.py <url>")
        print('Example: python test_query.py "https://example.com/article"')
        sys.exit(1)
    
    url = sys.argv[1]
    
    # Get summary from API
    summary = summarize_article(url)
    
    # Write to file
    output_file = "test_response.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"URL: {url}\n")
        f.write("=" * 80 + "\n\n")
        f.write(summary)
        f.write("\n")
    
    print(f"\n✓ Summary written to {output_file}")
    print("\nPreview:")
    print("-" * 80)
    print(summary[:500] + ("..." if len(summary) > 500 else ""))


if __name__ == "__main__":
    main()
