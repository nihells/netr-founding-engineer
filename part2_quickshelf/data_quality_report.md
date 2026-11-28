# QuickShelf Data Quality Report

## Dataset Scope

- Historical period: November 1–14, 2026
- Stores: 12
- Keywords: 12
- Expected search combinations: 2,016
- Attempted search combinations: 2,016

## Collection Results

| Metric | Value |
|---|---:|
| Complete searches | 1,961 |
| Partial searches | 55 |
| Failed searches | 0 |
| Pending searches | 0 |
| Saved pages | 5,602 |
| Product records | 39,496 |
| Valid empty searches | 70 |
| Complete-search coverage | 97.27% |
| First-screen coverage | 100% |
| Unmeasured first screens | 0 |

## Request Reliability

The recorded request history contains:

- 5,605 successful requests
- 275 HTTP 502 responses
- 197 HTTP 500 responses
- 246 invalid HTTP 200 responses

Three successful requests were made during the
initial smoke test and were not persisted as
crawl pages.

The crawler uses bounded concurrency, rate limiting,
response validation, exponential backoff, jitter,
and a maximum of five attempts per page request.

## Persistent API Failures

All 55 partial searches occurred on November 9, 2026.

Affected stores:

- S01
- S02
- S04
- S05
- S06

Each affected store had 11 partial searches.

The affected searches successfully downloaded page 1,
but page 2 repeatedly returned HTTP 502.

The observed failure pattern indicates a persistent
API-side issue.

Missing pages were not fabricated or treated as
empty results.

## Data Integrity

The database audit reported:

- SQLite integrity check: OK
- Foreign key violations: 0
- Duplicate product positions: 0
- Complete-search count mismatches: 0
- Page result count mismatches: 0

## Restart Recovery Verification

The crawler was deliberately interrupted during
a 100-job batch.

Before restart:

- Completed searches: 158
- Interrupted searches: 8
- Saved pages: 453
- Saved products: 3,206

After restart:

- Completed searches: 258
- Interrupted searches: 0
- Saved pages: 730
- Saved products: 5,152

Eight interrupted jobs were recovered.

Six jobs resumed from existing checkpoints,
reusing seven previously committed pages.

## Brand Distribution

| Brand | Product records |
|---|---:|
| Peakfuel | 8,726 |
| Brawn | 8,260 |
| Cocobloom | 5,905 |
| Nutrova | 5,712 |
| FitFolk | 5,605 |
| Grainly | 5,288 |

Original brand names are preserved in storage.

## Analytics Implications

All 2,016 searches have a validated first page.

First-screen visibility can therefore be calculated
across the entire requested historical period.

The 70 legitimate empty searches are measured
observations, not missing measurements.

Metrics requiring deeper search results must account
for the 55 partially collected searches.

Missing observations must never be interpreted
as zero visibility or zero availability.

Product records represent observed search listings,
not necessarily unique products or actual sales.

## Limitations

- Full pagination coverage is 97.27%.
- Persistent HTTP 502 failures prevented collection
  of later pages for 55 searches.
- The crawler currently supports a single active
  crawler process.
- Request history records completed request attempts;
  requests interrupted before logging may be absent.
- Search visibility is not equivalent to sales,
  revenue, or actual customer impressions.