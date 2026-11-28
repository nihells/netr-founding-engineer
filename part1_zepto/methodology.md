# Part 1 — Zepto Data Collection Methodology

## Objective

The objective was to collect location-specific search results from Zepto for The Whole Truth and competing brands across three Bengaluru localities and ten search keywords.

## Endpoint Discovery and Collection

I inspected browser network requests and identified the following search endpoint:

`GET https://bff-gateway.zepto.com/search-federator-service/api/v1/search`

The observed query parameters were `query`, `mode` and `pageNumber`. A standalone Python HTTPX request returned HTTP 202 with an empty response body and an `x-amzn-waf-action: challenge` header.

Rather than bypassing the security mechanism, I used browser-captured API responses as a fallback. HAR files were processed programmatically to extract matching HTTP 200 JSON responses, validate pagination metadata and generate structured CSV records. This fallback does not satisfy the standalone direct API crawling requirement in full.

## Location and Data Verification

The collection covered Koramangala 5th Block, Whitefield ITPL Main Road and Yelahanka New Town, with all ten requested keywords represented in each locality.

An initial store consistency check identified possible cross-location contamination. Four affected search combinations were recaptured and validated. The final dataset contains 3,709 product records across six distinct store IDs, with no store IDs shared between localities.

Distinct store IDs support location consistency but do not independently confirm the exact delivery address or PIN code.

## Parsing and Validation

The parser extracts product names, brands, prices, stock status, available quantities, store IDs and product positions. Selling prices are converted from paise to rupees.

Regular search positions are converted from zero-based to one-based indexing. Out-of-stock widget positions are left blank when their global rank cannot be established. Recommendation sections are excluded, while duplicate API positions are retained and flagged rather than silently corrected.

The final dataset contains 3,532 ranked records and 177 records with unknown ranks. Pagination is complete for 21 of the 30 search combinations. Only one combination satisfies the parser's structural completeness checks.

## Timestamp Recovery

The initial extraction used file modification timestamps. These were replaced through SHA-256 content matching against the original HAR responses.

Of 152 response pages, 114 had uniquely matched request timestamps, 31 had ambiguous timestamps and seven had no matching timestamp. Consequently, 2,725 product records contain verified UTC timestamps and 984 have blank timestamps.

A before-and-after comparison confirmed that all 3,709 product records and their non-timestamp fields remained unchanged.

## Rate Limits, Sessions and Limitations

The browser maintained its normal session during collection. Automated Zepto rate limits and retry behaviour could not be measured because the standalone request encountered a WAF challenge. No security controls were bypassed.

The relationship between the observed advertising flag and all sponsored placements could not be established. Sponsorship is therefore left unknown for all records.

The Whole Truth appeared in eight captured records, all marked out of stock. Two records had API-reported position 1 in searches containing duplicate positions, so these cannot be treated as reliable first-place rankings.

The dataset represents partial observed search results, not a complete or continuously updated inventory. No search combination satisfies all structural, ranking, sponsorship and timestamp completeness requirements.

## Deliverables

- Structured product CSV.
- Pagination and data-quality coverage report.
- Timestamp recovery manifest.
- Endpoint discovery and direct HTTP test code.
- HAR extraction, parsing and validation utilities.
- Sanitized API response samples.

Sensitive browser session information and original HAR files are excluded from the submission.