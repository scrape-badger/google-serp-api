"""Search Google (Light, organic results only) with the ScrapeBadger Google SERP API.

Run:  SCRAPEBADGER_API_KEY=your_key python examples/python/light-search.py
Docs: https://docs.scrapebadger.com/api-reference/endpoint/google/light-search
"""

import json
import os

import requests

API_KEY = os.environ["SCRAPEBADGER_API_KEY"]

response = requests.get(
    "https://scrapebadger.com/v1/google/light/search",
    headers={"X-API-Key": API_KEY},
    params={
        "q": "python web scraping tutorial",
        "gl": "us",
        "hl": "en",
    },
    timeout=120,
)
response.raise_for_status()
print(json.dumps(response.json(), indent=2, ensure_ascii=False))
