#!/usr/bin/env bash
# Search Google from a city with the ScrapeBadger Google SERP API.
# The same endpoint with a city-level location, so local results and their order match
# what a searcher in that city sees.
# Run:  SCRAPEBADGER_API_KEY=your_key bash examples/curl/search-local.sh
# Docs: https://docs.scrapebadger.com/api-reference/google/google-search/google-web-search

curl -sS --max-time 120 -G "https://scrapebadger.com/v1/google/search" \
  -H "X-API-Key: $SCRAPEBADGER_API_KEY" \
  --data-urlencode 'q=coffee shops' \
  --data-urlencode 'location=Austin, Texas, United States'
