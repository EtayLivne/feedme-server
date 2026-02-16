#!/bin/bash

# Test script for FeedMe API queries

if [ -z "$1" ]; then
    echo "Usage: $0 \"your query text\""
    echo "Example: $0 \"Could you please share the secret?\""
    exit 1
fi

QUERY="$1"
URL="${2:-http://localhost:8000/api/v1/query}"

echo "Sending query: $QUERY"
echo "To endpoint: $URL"
echo "---"

curl -X POST "$URL" \
  -H "Content-Type: application/json" \
  -d "{\"content\":\"$QUERY\"}" \
  -s | jq -r '.content // .'

echo ""
