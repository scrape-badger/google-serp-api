// Search Google from a city with the ScrapeBadger Google SERP API.
//
// The same endpoint with a city-level location, so local results and their order match
// what a searcher in that city sees.
//
// Run:  SCRAPEBADGER_API_KEY=your_key node examples/nodejs/search-local.mjs  (Node.js 18+)
// Docs: https://docs.scrapebadger.com/api-reference/google/google-search/google-web-search

const params = new URLSearchParams({
  q: 'coffee shops',
  location: 'Austin, Texas, United States',
});

const response = await fetch(`https://scrapebadger.com/v1/google/search?${params}`, {
  headers: { 'X-API-Key': process.env.SCRAPEBADGER_API_KEY },
  signal: AbortSignal.timeout(120000),
});
if (!response.ok) {
  throw new Error(`HTTP ${response.status}: ${await response.text()}`);
}
console.log(JSON.stringify(await response.json(), null, 2));
