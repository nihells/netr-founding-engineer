# Zepto API Discovery

## Search Endpoint

Method: GET
Endpoint: /search-federator-service/api/v1/search

Observed parameters:
- query
- mode
- pageNumber

## Verified Response Fields

- Product name
- Brand
- Selling price (in paise)
- Available quantity
- Stock status
- Store ID
- Product position
- Pagination metadata

## Sponsorship

The response contains an is_fly_wheel_ad field.
Its relationship to all sponsored placements requires
further validation.

## Direct HTTP Request Test

Client: Python HTTPX
HTTP status: 202
Content type: text/html
WAF action: challenge
Server: CloudFront
Response size: 0 bytes

## Limitation

The search endpoint returns product JSON through the
normal browser session, but the standalone HTTP client
received a WAF challenge.

No security controls were bypassed.
Direct programmatic data retrieval remains unverified.