# API limit handling

This project now handles provider limits in a compliant way:

- Caches successful API responses under `.api_cache/` and reuses them before making new requests.
- Reuses stale cache when a provider is temporarily unreachable or returns 401/403/429.
- Applies a minimum interval between outbound API requests.
- Puts a provider/key on cooldown after limit/auth responses.

It does not bypass provider limits or automate account/key creation. If a provider is limited and no cache exists, the app falls back to local model/data where implemented.
