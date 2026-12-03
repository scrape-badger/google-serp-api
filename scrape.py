#!/usr/bin/env python3
"""Free Google rank tracker: Google organic results for your keywords to CSV or JSON.

    pip install -r requirements.txt
    export SCRAPEBADGER_API_KEY="your_api_key"   # 1,000 free credits: https://scrapebadger.com/auth/signup?utm_source=github&utm_medium=referral&utm_campaign=repos&utm_content=google-serp-api
    python scrape.py "best crm software" "crm for startups" --track hubspot.com --out ranks.csv
    python scrape.py --keywords keywords.txt --country gb --out serp.csv

Without --track, one row per organic result (keyword, position, title, link, domain,
snippet). With --track example.com, one row per keyword with that domain's best position
(empty when it is not in the pages fetched). Runs on the ScrapeBadger Google SERP API
(https://scrapebadger.com/google-scraper-api/serp?utm_source=github&utm_medium=referral&utm_campaign=repos&utm_content=google-serp-api), one request per keyword per page of 10 results.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from scrapebadger import (
    AuthenticationError,
    InsufficientCreditsError,
    ScrapeBadger,
    ScrapeBadgerError,
)

RESULT_COLUMNS = ["keyword", "position", "title", "link", "domain", "snippet", "date"]
RANK_COLUMNS = ["keyword", "domain", "position", "title", "link", "checked_at"]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Google organic results and rank tracking for a list of keywords.",
        epilog='Example: python scrape.py "best crm software" --track hubspot.com --out ranks.csv',
    )
    p.add_argument("keyword", nargs="*", help="keywords to search (or use --keywords FILE)")
    p.add_argument("--keywords", type=Path, help="a text file with one keyword per line")
    p.add_argument(
        "--track",
        metavar="DOMAIN",
        help="report this domain's position per keyword instead of every result, e.g. hubspot.com",
    )
    p.add_argument(
        "--pages", type=int, default=1, help="pages of 10 results per keyword (default 1)"
    )
    p.add_argument("--country", default="us", help="country code for results (default us)")
    p.add_argument("--language", default="en", help="language code for results (default en)")
    p.add_argument("--location", help='search from a place, e.g. "Austin, Texas, United States"')
    p.add_argument(
        "--device", choices=["desktop", "mobile"], default="desktop", help="default desktop"
    )
    p.add_argument(
        "--out", default="serp.csv", help="output file, .csv or .json (default serp.csv)"
    )
    args = p.parse_args()
    keywords = list(args.keyword)
    if args.keywords:
        keywords += [k.strip() for k in args.keywords.read_text().splitlines() if k.strip()]
    if not keywords:
        p.error("give at least one keyword, or --keywords FILE")
    args.keyword = list(dict.fromkeys(keywords))
    return args


def domain_of(link: str | None) -> str:
    host = (urlsplit(link or "").hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def matches(domain: str, tracked: str) -> bool:
    tracked = tracked.lower().removeprefix("www.")
    return domain == tracked or domain.endswith("." + tracked)


async def search(client: ScrapeBadger, args: argparse.Namespace, keyword: str) -> list[dict]:
    results: list[dict[str, Any]] = []
    for page in range(args.pages):
        data = await client.google.search.search(
            keyword,
            gl=args.country,
            hl=args.language,
            location=args.location,
            device=args.device,
            start=page * 10,
        )
        organic = data.get("organic_results") or []
        for item in organic:
            link = item.get("link")
            results.append(
                {
                    "keyword": keyword,
                    "position": len(results) + 1,
                    "title": item.get("title"),
                    "link": link,
                    "domain": domain_of(link),
                    "snippet": item.get("snippet"),
                    "date": item.get("date"),
                }
            )
        if not organic:
            break
    return results


async def scrape(args: argparse.Namespace, api_key: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    checked_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: UP017 (3.10)
    async with ScrapeBadger(api_key=api_key) as client:
        for keyword in args.keyword:
            results = await search(client, args, keyword)
            if not args.track:
                rows += results
                print(f"{keyword!r}: {len(results)} results", file=sys.stderr)
                continue
            hit = next((r for r in results if matches(r["domain"], args.track)), None)
            rows.append(
                {
                    "keyword": keyword,
                    "domain": args.track,
                    "position": hit["position"] if hit else None,
                    "title": hit["title"] if hit else None,
                    "link": hit["link"] if hit else None,
                    "checked_at": checked_at,
                }
            )
            where = f"#{hit['position']}" if hit else f"not in the top {len(results)}"
            print(f"{keyword!r}: {args.track} {where}", file=sys.stderr)
    return rows


def save(rows: list[dict[str, Any]], out: Path, columns: list[str]) -> None:
    if out.suffix.lower() == ".json":
        out.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
        return
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    args = parse_args()
    api_key = os.environ.get("SCRAPEBADGER_API_KEY")
    if not api_key:
        print(
            "Set SCRAPEBADGER_API_KEY first. Get a free key (1,000 credits, no card) at https://scrapebadger.com/auth/signup?utm_source=github&utm_medium=referral&utm_campaign=repos&utm_content=google-serp-api",
            file=sys.stderr,
        )
        return 2
    try:
        rows = asyncio.run(scrape(args, api_key))
    except AuthenticationError:
        print("The API key was not accepted. Check SCRAPEBADGER_API_KEY.", file=sys.stderr)
        return 1
    except InsufficientCreditsError:
        print("Out of credits. Top up at https://scrapebadger.com/pricing?utm_source=github&utm_medium=referral&utm_campaign=repos&utm_content=google-serp-api", file=sys.stderr)
        return 1
    except ScrapeBadgerError as exc:
        print(f"The request failed: {exc}", file=sys.stderr)
        return 1
    out = Path(args.out)
    save(rows, out, RANK_COLUMNS if args.track else RESULT_COLUMNS)
    print(f"Saved {len(rows)} rows to {out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
