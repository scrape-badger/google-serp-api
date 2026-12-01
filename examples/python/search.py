"""Search Google with the ScrapeBadger Google SERP API.

Run:  SCRAPEBADGER_API_KEY=your_key python examples/python/search.py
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
        "q": "tesla model y",
        "gl": "us",
        "hl": "en",
        "ai_overview": True,
    },
    timeout=120,
)
response.raise_for_status()
print(json.dumps(response.json(), indent=2, ensure_ascii=False))
