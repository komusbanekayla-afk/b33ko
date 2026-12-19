# scripts

- `seed.mjs` — inserts baseline rows (agents, integrations, workflows,
  schedule, settings) plus the 103 reconciled catalog rows from
  `seed_catalog.json`. Reads Supabase URL + anon key from `.env`.
  Run: `node scripts/seed.mjs`

`seed_catalog.json` at repo root is the reconciled catalog extracted from
the reference PDF (hark-open/catalog/catalog.json, pp. 43–52):
86 Blueprint / 11 Record only / 6 In v1.0 across 17 categories.
