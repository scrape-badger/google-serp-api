#!/usr/bin/env bash
# Search Google (Light, organic results only) with the ScrapeBadger Google SERP API.
# Run:  SCRAPEBADGER_API_KEY=your_key bash examples/curl/light-search.sh
# Docs: https://docs.scrapebadger.com/api-reference/endpoint/google/light-search

curl -sS --max-time 120 -G "https://scrapebadger.com/v1/google/light/search" \
  -H "X-API-Key: $SCRAPEBADGER_API_KEY" \
  --data-urlencode 'q=python web scraping tutorial' \
  --data-urlencode 'gl=us' \
  --data-urlencode 'hl=en'
