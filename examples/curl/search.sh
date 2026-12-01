#!/usr/bin/env bash
# Search Google with the ScrapeBadger Google SERP API.
# Run:  SCRAPEBADGER_API_KEY=your_key bash examples/curl/search.sh
# Docs: https://docs.scrapebadger.com/api-reference/google/google-search/google-web-search

curl -sS --max-time 120 -G "https://scrapebadger.com/v1/google/search" \
  -H "X-API-Key: $SCRAPEBADGER_API_KEY" \
  --data-urlencode 'q=tesla model y' \
  --data-urlencode 'gl=us' \
  --data-urlencode 'hl=en' \
  --data-urlencode 'ai_overview=true'
