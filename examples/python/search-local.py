"""Search Google from a city with the ScrapeBadger Google SERP API.

The same endpoint with a city-level location, so local results and their order match
what a searcher in that city sees.

Run:  SCRAPEBADGER_API_KEY=your_key python examples/python/search-local.py
Docs: https://docs.scrapebadger.com/api-reference/google/google-search/google-web-search
"""

import json
import os

import requests

API_KEY = os.environ["SCRAPEBADGER_API_KEY"]

response = requests.get(
    "https://scrapebadger.com/v1/google/search",
    headers={"X-API-Key": API_KEY},
    params={
        "q": "coffee shops",
        "location": "Austin, Texas, United States",
    },
    timeout=120,
)
response.raise_for_status()
print(json.dumps(response.json(), indent=2, ensure_ascii=False))
