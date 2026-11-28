<div align="center">

<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&color=0:0F172A,50:115E59,100:14B8A6&height=240&section=header&text=NETR&fontSize=80&fontColor=FFFFFF&animation=fadeIn&fontAlignY=38&desc=Founding%20Engineer%20Take-Home%20Assignment&descAlignY=62&descSize=18"/>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=500&size=22&pause=1200&color=14B8A6&center=true&vCenter=true&width=700&lines=Reliable+Data+Collection;Intelligent+Brand+Analytics;Evidence-Grounded+AI;Engineering+for+Reliability+and+Scale" alt="Project highlights"/>

# Data Collection & Brand Intelligence Platform

**Reliable Crawling · Deterministic Analytics · Evidence-Grounded AI**

Developed by **Nihell S**

<br/>

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-Frontend-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

![Gemini](https://img.shields.io/badge/Gemini-AI_Assistant-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-Build_Tool-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-133_Passed-0F766E?style=for-the-badge&logo=pytest&logoColor=white)
![HTTPX](https://img.shields.io/badge/HTTPX-Async_Client-2563EB?style=for-the-badge)

<br/>

[Overview](#1-project-overview) •
[Architecture](#5-system-architecture) •
[Results](#8-verified-collection-results) •
[Dashboard](#10-brand-intelligence-dashboard) •
[AI Assistant](#11-ai-assistant)

[Installation](#12-installation-and-setup) •
[Testing](#14-automated-testing) •
[Scaling](#16-scaling-strategy) •
[Limitations](#17-known-limitations-and-deliberately-omitted-work)

</div>

---

## Project at a Glance

<div align="center">

<table>
<tr>
<td align="center" width="25%">
<h1>39,496</h1>
<b>QuickShelf Listings</b>
</td>
<td align="center" width="25%">
<h1>2,016</h1>
<b>Search Jobs</b>
</td>
<td align="center" width="25%">
<h1>100%</h1>
<b>First-Screen Coverage</b>
</td>
<td align="center" width="25%">
<h1>133</h1>
<b>Passing Tests</b>
</td>
</tr>
<tr>
<td align="center">
<h2>3,709</h2>
<b>Zepto Listings</b>
</td>
<td align="center">
<h2>5,602</h2>
<b>Validated QuickShelf Pages</b>
</td>
<td align="center">
<h2>97.27%</h2>
<b>Complete-Search Coverage</b>
</td>
<td align="center">
<h2>14 Days</h2>
<b>Historical Analysis</b>
</td>
</tr>
</table>

![Database Integrity](https://img.shields.io/badge/Database_Integrity-Passed-059669?style=flat-square)
![Restart Recovery](https://img.shields.io/badge/Restart_Recovery-Verified-059669?style=flat-square)
![First Screen](https://img.shields.io/badge/First_Screen-100%25-059669?style=flat-square)
![Full Collection](https://img.shields.io/badge/Full_Collection-97.27%25-0F766E?style=flat-square)

</div>

> [!NOTE]
> All figures represent recorded development and validation results.
> First-screen coverage and complete-search coverage are distinct measurements.

---

## 1. Project Overview

This project was developed as part of the Netr Founding Engineer take-home assignment.

It combines reliable data collection, deterministic analytics, interactive visualization, and evidence-grounded artificial intelligence.

<table>
<tr>
<td width="50%" valign="top">

<h3>Part 1 — Zepto</h3>

<b>Real-world API investigation and data collection</b>

<ul>
<li>Search endpoint discovery</li>
<li>Location-specific observations</li>
<li>Product and inventory extraction</li>
<li>Pagination validation</li>
<li>Timestamp recovery</li>
<li>Store consistency checks</li>
<li>Structured CSV deliverables</li>
</ul>

<b>Target brand:</b> The Whole Truth

</td>
<td width="50%" valign="top">

<h3>Part 2 — QuickShelf</h3>

<b>End-to-end brand intelligence platform</b>

<ul>
<li>Asynchronous historical crawler</li>
<li>Resumable page-level checkpoints</li>
<li>Transactional database</li>
<li>Weighted visibility analytics</li>
<li>Interactive React dashboard</li>
<li>Evidence-grounded AI assistant</li>
<li>Automated testing</li>
</ul>

<b>Target brand:</b> Peakfuel

</td>
</tr>
</table>

> [!IMPORTANT]
> Zepto standalone API requests encountered a WAF challenge.
> Browser-captured API responses were used as a documented fallback.
> The standalone direct API crawling requirement remains partially fulfilled.

The implementation prioritizes verifiable engineering results, transparent data quality, and reliable recovery over unsupported claims of completeness.

---

## 2. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Language | Python 3.13 | Data collection and backend logic |
| HTTP Client | HTTPX | Asynchronous API requests |
| Streaming Parser | ijson | Processing large HAR captures |
| Validation | Pydantic | Structured response validation |
| Database | SQLite with WAL | Transactional storage and recovery |
| Backend | FastAPI | REST API and analytics services |
| Frontend | React | Interactive brand dashboard |
| Build Tool | Vite | Frontend development and builds |
| Visualization | Recharts | Historical and comparative charts |
| Icons | Lucide React | Dashboard interface |
| AI Integration | Google Gemini | Natural-language interpretation |
| Testing | Pytest | Automated validation |
| Version Control | Git | Source code management |

---

## 3. Part 1 — Zepto Data Collection

### Objective

Collect search visibility, product availability, pricing, and inventory observations for The Whole Truth and competing brands across three Bengaluru localities.

### Collection Scope

| Locality | Requested PIN Code |
|---|---|
| Koramangala 5th Block | 560095 |
| Whitefield ITPL Main Road | 560066 |
| Yelahanka New Town | 560064 |

The ten requested search keywords were:

| Keyword | Keyword |
|---|---|
| Protein bar | Dark chocolate |
| Peanut butter | Muesli |
| Greek yogurt | Ice cream |
| Cold coffee | Chips |
| Energy drink | Paneer |

All 30 locality-keyword combinations are represented in the collected dataset.

Exact delivery address and PIN verification remains incomplete.

### Endpoint Discovery

Browser network inspection identified the following search endpoint:

```http
GET https://bff-gateway.zepto.com/search-federator-service/api/v1/search
```

Observed query parameters:

```text
query
mode
pageNumber
```

A standalone HTTPX request returned:

```text
HTTP Status: 202
Response Body: Empty
WAF Action: challenge
```

I did not attempt to bypass the security challenge.

Instead, I implemented a fallback that extracts actual API responses from browser-generated HAR captures and processes them into structured CSV records.

This fallback provides useful observed data but does not fully satisfy the standalone direct API crawling requirement.

### Collection Pipeline

```mermaid
flowchart LR
    A["Endpoint Discovery"] --> B["Direct HTTP Test"]
    B --> C["WAF Challenge"]
    C --> D["Browser API Captures"]
    D --> E["HAR Extraction"]
    E --> F["Response Validation"]
    F --> G["Timestamp Recovery"]
    G --> H["Structured CSV"]
    H --> I["Coverage Audit"]

    classDef process fill:#134e4a,stroke:#14b8a6,color:#ffffff
    classDef warning fill:#78350f,stroke:#f59e0b,color:#ffffff
    classDef output fill:#1e3a8a,stroke:#60a5fa,color:#ffffff

    class A,B,D,E,F,G process
    class C warning
    class H,I output
```

### Collection Results

| Metric | Result |
|---|---:|
| Localities represented | 3 |
| Keywords | 10 |
| Search combinations represented | 30 |
| Captured response pages | 152 |
| Product records | 3,709 |
| Records with reported ranks | 3,532 |
| Records with unknown ranks | 177 |
| Distinct store IDs | 6 |
| Store IDs shared between localities | 0 |
| Pagination-complete searches | 21/30 |
| Structurally complete searches | 1/30 |
| Records with verified timestamps | 2,725 |
| Records without verified timestamps | 984 |
| Records with unknown sponsorship | 3,709 |
| Fully verified search combinations | 0/30 |

### Location Consistency

An initial validation identified possible cross-location contamination.

Four affected search combinations were recaptured and checked against their store identifiers.

The final dataset contains six distinct store IDs, with no store IDs shared between the three localities.

| Locality | Product Records | Distinct Stores |
|---|---:|---:|
| Koramangala | 470 | 2 |
| Whitefield | 1,550 | 2 |
| Yelahanka | 1,689 | 2 |
| **Total** | **3,709** | **6** |

Store consistency supports locality separation but does not independently prove exact delivery address or PIN accuracy.

### Data Processing

The parser:

- Extracts product names, brands, prices, availability, available quantities, and store identifiers.
- Converts selling prices from paise to rupees.
- Converts regular zero-based search positions into one-based positions.
- Leaves uncertain out-of-stock widget positions blank.
- Excludes recommendation sections.
- Preserves and flags duplicate API-reported positions.
- Leaves unverified sponsorship classifications blank.
- Recovers timestamps through SHA-256 matching against captured response content.

### Timestamp Verification

| Timestamp Status | Response Pages |
|---|---:|
| Uniquely matched | 114 |
| Ambiguous | 31 |
| Not found | 7 |
| **Total** | **152** |

A before-and-after comparison confirmed that timestamp correction did not change any of the 3,709 product records or their non-timestamp fields.

Only uniquely matched capture timestamps were included in the final CSV.

### Sponsorship Verification

Advertising-related metadata was inspected across the captured responses.

Although no positive flywheel advertising flags were observed, the available metadata did not establish a reliable classification of every sponsored or organic placement.

Therefore, sponsorship remains unknown for all records rather than assigning unsupported classifications.

### Brand Observations

The Whole Truth appeared in eight captured records, all marked out of stock.

Two records had API-reported position 1 in searches containing duplicate positions.

These observations cannot be treated as verified first-place rankings.

The findings describe the captured observations only, not the brand's complete inventory or market availability.

### Part 1 Deliverables

| Deliverable | File |
|---|---|
| Product dataset | [zepto_products.csv](part1_zepto/output/zepto_products.csv) |
| Coverage report | [coverage_report.json](part1_zepto/output/coverage_report.json) |
| Timestamp manifest | [capture_timestamps.json](part1_zepto/output/capture_timestamps.json) |
| Sponsorship audit | [sponsorship_audit.txt](part1_zepto/output/sponsorship_audit.txt) |
| Methodology | [methodology.md](part1_zepto/methodology.md) |
| Endpoint discovery | [discovery_notes.md](part1_zepto/discovery_notes.md) |
| Direct API test | [test_api.py](part1_zepto/test_api.py) |
| HAR extraction | [extract_har.py](part1_zepto/extract_har.py) |
| Product parser | [parser.py](part1_zepto/parser.py) |
| Sanitized responses | [sample_responses](part1_zepto/sample_responses/) |

> [!WARNING]
> Original HAR captures and sensitive browser session information are excluded.
> The three submitted response samples are sanitized versions of captured API responses, not untouched original responses.

Full historical CSV regeneration requires the original capture files.

The submitted samples support inspection of the extraction structure, not complete historical reproduction.

---

## 4. Part 2 — QuickShelf Brand Intelligence

### Objective

Build a reliable historical crawler and a brand intelligence application that helps a Peakfuel brand manager understand search performance, stock availability, competitors, and historical changes.

### Dataset Scope

| Attribute | Value |
|---|---|
| Target brand | Peakfuel |
| Historical period | November 1–14, 2026 |
| Stores | 12 |
| Keywords | 12 |
| Cities | Bengaluru and Pune |
| Expected search combinations | 2,016 |
| Maximum pages per search | 3 |
| Maximum products per page | 8 |

### Core Capabilities

- Historical data collection
- Fault-tolerant crawling
- Restart recovery
- Response integrity validation
- Weighted search visibility
- Organic and sponsored analysis
- Competitor intelligence
- Product availability monitoring
- Historical trend analysis
- Evidence-grounded AI questions

---

## 5. System Architecture

```mermaid
flowchart TD
    A["QuickShelf Mock API"] --> B["Async HTTP Client"]
    B --> C["Validation and Retry Engine"]
    C --> D["Resumable Crawler"]
    D --> E[("SQLite Database")]

    E --> F["Deterministic Analytics Layer"]

    F --> G["FastAPI Dashboard API"]
    G --> H["React Intelligence Dashboard"]

    H --> J["Natural Language Question"]
    J --> K["AI Query Planner"]
    K --> I["Evidence Retrieval"]
    F --> I

    I --> L["Gemini AI"]
    L --> M["Evidence Reference Validation"]
    M --> N["Grounded Answer"]
    N --> H

    classDef source fill:#0f172a,stroke:#64748b,color:#ffffff
    classDef processing fill:#134e4a,stroke:#14b8a6,color:#ffffff
    classDef database fill:#1e3a8a,stroke:#60a5fa,color:#ffffff
    classDef ai fill:#312e81,stroke:#818cf8,color:#ffffff
    classDef frontend fill:#065f46,stroke:#34d399,color:#ffffff

    class A,J source
    class B,C,D,F,G processing
    class E database
    class I,K,L,M,N ai
    class H frontend
```

The dashboard and AI assistant share the same deterministic analytics layer to reduce inconsistent calculations.

---

## 6. Crawler Design

### Metadata Discovery

The crawler retrieves store and keyword metadata from the supplied API and initializes a job for every store-keyword-date combination.

Each job is uniquely identified by:

```text
store_id + keyword + day
```

Store IDs are preserved independently, even when stores have identical geographic coordinates.

### Request Configuration

| Configuration | Value |
|---|---:|
| Maximum concurrent requests | 8 |
| Request rate | 10 requests/second |
| Request timeout | 15 seconds |
| Maximum retries | 4 |
| Maximum attempts | 5 |
| Initial backoff | 1 second |
| Products per page | 8 |
| Maximum pages | 3 |

The crawler uses bounded asynchronous HTTP requests, exponential backoff, jitter, Retry-After handling, response validation, and structured request logging.

The rate and concurrency settings are conservative implementation choices, not a claim about the API provider's maximum supported throughput.

### Response Validation

Responses are checked for:

- Correct store identity.
- Correct keyword.
- Correct historical date.
- Correct page number.
- Presence of total result count.
- Consistency of totals across pages.
- Expected result count.
- Pagination consistency.
- Valid product positions.
- Required product fields.

An HTTP 200 response is not automatically considered valid.

Malformed or inconsistent responses are retried and recorded.

### Checkpointing and Recovery

Validated pages and their product records are committed atomically.

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> InProgress
    InProgress --> Complete: All pages validated
    InProgress --> Partial: Some pages saved
    InProgress --> Failed: No pages saved
    InProgress --> Pending: Interrupted without checkpoint
    Partial --> InProgress: Resume checkpoint
    Failed --> InProgress: Retry job
    Complete --> [*]
```

On restart, interrupted jobs are recovered.

Previously committed pages are reused, and completed jobs are skipped.

This avoids unnecessarily downloading successful pages again.

The current implementation supports one active crawler process.

---

## 7. Database Design

SQLite was selected because it provides transactional storage, straightforward local setup, indexing, and sufficient capacity for this assignment.

The database uses WAL mode and foreign key enforcement.

### Database Relationships

```mermaid
erDiagram
    STORES ||--o{ CRAWL_JOBS : contains
    KEYWORDS ||--o{ CRAWL_JOBS : defines
    CRAWL_JOBS ||--o{ CRAWL_PAGES : checkpoints
    CRAWL_PAGES ||--o{ SEARCH_RESULTS : contains
    CRAWL_JOBS ||--o{ CRAWL_ATTEMPTS : records

    STORES {
        string store_id PK
        string name
        string city
        float lat
        float lng
    }

    KEYWORDS {
        string keyword PK
        int monthly_searches
    }

    CRAWL_JOBS {
        string store_id PK
        string keyword PK
        string day PK
        string status
        int expected_total
    }

    CRAWL_PAGES {
        string store_id PK
        string keyword PK
        string day PK
        int page PK
        int reported_total
        int result_count
        string raw_json
    }

    SEARCH_RESULTS {
        string store_id PK
        string keyword PK
        string day PK
        int position PK
        string product_id
        string brand
        float price
        boolean in_stock
        boolean sponsored
    }

    CRAWL_ATTEMPTS {
        int attempt_id PK
        int http_status
        string outcome
        string error_message
        float duration_ms
    }
```

The diagram highlights the main fields and relationships rather than every database column.

| Table | Purpose |
|---|---|
| stores | Store metadata |
| keywords | Keyword metadata and search volumes |
| crawl_jobs | Search-level progress and completion state |
| crawl_pages | Validated page responses and checkpoints |
| search_results | Structured product listing observations |
| crawl_attempts | HTTP attempts, failures, and validation history |

Primary keys and foreign keys protect against duplicate records and inconsistent relationships.

Raw validated QuickShelf response bodies are retained for auditing.

---

## 8. Verified Collection Results

<div align="center">

![First Screen](https://img.shields.io/badge/First_Screen_Coverage-100%25-059669?style=for-the-badge)
![Full Coverage](https://img.shields.io/badge/Complete_Search_Coverage-97.27%25-0F766E?style=for-the-badge)

</div>

| Metric | Result |
|---|---:|
| Expected searches | 2,016 |
| Attempted searches | 2,016 |
| Complete searches | 1,961 |
| Partial searches | 55 |
| Failed searches | 0 |
| Pending searches | 0 |
| Saved pages | 5,602 |
| Product listing records | 39,496 |
| Valid empty searches | 70 |
| First-screen coverage | 100% |
| Complete-search coverage | 97.27% |
| Unmeasured first screens | 0 |

### Persistent API Failures

All 55 partial searches occurred on November 9, 2026.

| Affected Store | Partial Searches |
|---|---:|
| S01 | 11 |
| S02 | 11 |
| S04 | 11 |
| S05 | 11 |
| S06 | 11 |
| **Total** | **55** |

The first page was successfully collected, but page two repeatedly returned HTTP 502.

> [!IMPORTANT]
> Missing pages were not fabricated or treated as empty results.
> All 2,016 first screens were successfully validated, while 55 searches remain incomplete at deeper pagination levels.

### Request History

| Outcome | Count |
|---|---:|
| Successful requests | 5,605 |
| HTTP 502 responses | 275 |
| HTTP 500 responses | 197 |
| Invalid HTTP 200 responses | 246 |
| **Total recorded attempts** | **6,323** |

Three successful requests belong to the initial smoke test and were not saved as crawl pages.

No HTTP 429 responses were observed during the recorded collection run.

Rate-limit handling is implemented, but live HTTP 429 recovery was not observed.

### Database Integrity

| Validation | Result |
|---|---|
| SQLite integrity check | Passed |
| Foreign key violations | 0 |
| Duplicate product positions | 0 |
| Complete-search count mismatches | 0 |
| Page result count mismatches | 0 |

### Restart Recovery Test

The crawler was deliberately interrupted during a 100-job batch.

| Metric | Before Restart | After Restart |
|---|---:|---:|
| Completed searches | 158 | 258 |
| Interrupted searches | 8 | 0 |

Eight interrupted jobs were recovered.

Six jobs resumed from existing page-level checkpoints.

### Brand Distribution

| Brand | Product Listing Records |
|---|---:|
| Peakfuel | 8,726 |
| Brawn | 8,260 |
| Cocobloom | 5,905 |
| Nutrova | 5,712 |
| FitFolk | 5,605 |
| Grainly | 5,288 |
| **Total** | **39,496** |

These are observed product listings, not necessarily unique products.

Detailed results are available in the [QuickShelf Data Quality Report](part2_quickshelf/data_quality_report.md).

---

## 9. Analytics Methodology

### First-Screen Visibility

The first screen consists of search positions 1–8.

Visibility is calculated using validated first-screen product observations.

Each keyword is weighted by its supplied monthly search volume.

```text
Weighted visibility =
    Sum(keyword weight × brand slots)
    -------------------------------- × 100
    Sum(keyword weight × observed slots)
```

The denominator contains observed product slots across all brands.

Valid empty searches contribute to measured-search coverage but contain no occupied product slots.

Unmeasured searches are excluded from visibility calculations and reported separately.

### Organic and Sponsored Visibility

```text
Organic visibility =
    Weighted organic brand slots
    ---------------------------- × 100
    Weighted observed slots
```

```text
Sponsored visibility =
    Weighted sponsored brand slots
    ------------------------------ × 100
    Weighted observed slots
```

Both use the same denominator as overall visibility.

Organic and sponsored visibility therefore sum to overall visibility, subject to rounding.

### Stock Availability

```text
Stock availability =
    Weighted in-stock brand slots
    ----------------------------- × 100
    Weighted brand slots
```

This measures availability across observed brand listings, not total physical inventory.

### Coverage

```text
First-screen coverage =
    Validated first-screen searches
    ------------------------------- × 100
    Expected searches
```

```text
Complete-search coverage =
    Fully collected searches
    ------------------------ × 100
    Expected searches
```

These are separate measurements.

A partially collected search can still have a valid first screen.

### Additional Analytics Decisions

- Stores are treated equally because store-level traffic weights are unavailable.
- Brand names are normalized for case-insensitive comparison while original values remain stored.
- Percentage-point changes are calculated before rounding.
- Undefined ratios are represented as unavailable rather than zero.
- Stock alerts are grouped by product, store, and day.
- Conflicting stock observations are explicitly identified.
- Historical questions are anchored to the dataset's reporting date rather than the current system date.

---

## 10. Brand Intelligence Dashboard

### Application Preview

<div align="center">

<img src="docs/screenshots/dashboard-overview.png" alt="Peakfuel Brand Intelligence Dashboard" width="100%"/>

<br/>

<b>Peakfuel Intelligence Dashboard — Executive Overview</b>

<p>Weighted visibility, organic and sponsored performance, stock availability, and collection coverage.</p>

</div>

---

### Performance and Competitive Intelligence

<div align="center">

<img src="docs/screenshots/performance-analytics.png" alt="Historical Performance and Competitor Analytics" width="100%"/>

<p><b>Historical visibility trends and competitor comparison</b></p>

</div>

---

### Keyword and Store Intelligence

<div align="center">

<img src="docs/screenshots/keyword-store-analysis.png" alt="Keyword and Store Performance Analysis" width="100%"/>

<p><b>Keyword-level opportunities and store-level performance</b></p>

</div>

---

### Inventory and Stock Monitoring

<div align="center">

<img src="docs/screenshots/stock-alerts.png" alt="Product Stock Availability Alerts" width="100%"/>

<p><b>Product availability alerts and conflicting stock observations</b></p>

</div>

---

### Data Quality and Collection Transparency

<div align="center">

<img src="docs/screenshots/data-quality.png" alt="Collection Coverage and Data Quality Report" width="100%"/>

<p><b>Transparent reporting of collection coverage and API failures</b></p>

</div>

> [!NOTE]
> The screenshots show the implemented application using the collected historical QuickShelf dataset.

---

### Dashboard Features

The React dashboard provides an integrated view of Peakfuel's historical performance.

<table>
<tr>
<td width="50%" valign="top">

<h3>Performance Intelligence</h3>

<ul>
<li>Weighted visibility KPI</li>
<li>Organic visibility KPI</li>
<li>Sponsored visibility KPI</li>
<li>Stock availability KPI</li>
<li>Previous-day comparisons</li>
<li>Fourteen-day historical trends</li>
</ul>

</td>
<td width="50%" valign="top">

<h3>Actionable Insights</h3>

<ul>
<li>Keyword performance</li>
<li>Store and city performance</li>
<li>Competitor comparison</li>
<li>Stock alerts</li>
<li>Collection coverage</li>
<li>AI-powered natural-language questions</li>
</ul>

</td>
</tr>
</table>

### Interactive Filters

Users can filter the dashboard by:

- Reporting date
- City
- Store
- Keyword

Declining keyword priorities consider search volume and visibility changes, with complete first-screen coverage required for both comparison periods.

### Verified Dashboard Example

**Reporting date: November 14, 2026**

<div align="center">

<table>
<tr>
<td align="center" width="25%">
<h2>26.30%</h2>
<b>Overall Visibility</b>
</td>
<td align="center" width="25%">
<h2>24.68%</h2>
<b>Organic Visibility</b>
</td>
<td align="center" width="25%">
<h2>1.62%</h2>
<b>Sponsored Visibility</b>
</td>
<td align="center" width="25%">
<h2>90.39%</h2>
<b>Stock Availability</b>
</td>
</tr>
</table>

</div>

| Metric | Value |
|---|---:|
| Visibility change from previous day | -0.55 pp |
| Stock availability change | -3.30 pp |
| First-screen coverage | 100% |
| Complete-search coverage | 100% |

On November 9, the dashboard separately reports 100% first-screen coverage and 61.81% complete-search coverage.

This allows a brand manager to distinguish commercial observations from collection problems.

### Competitor Snapshot

| Brand | Weighted Visibility on November 14 |
|---|---:|
| Brawn | 29.21% |
| Peakfuel | 26.30% |
| Nutrova | 17.89% |
| Grainly | 11.14% |
| Cocobloom | 8.66% |
| FitFolk | 6.79% |

The displayed percentages may not sum to exactly 100% because of rounding.

---

## 11. AI Assistant

### Evidence-Grounded AI in Action

<div align="center">

<img src="docs/screenshots/ai-assistant.png" alt="Evidence-Grounded AI Assistant" width="100%"/>

<br/>

<b>Natural-Language Brand Intelligence</b>

<p>Historical comparisons, database-backed metrics, evidence references, and transparent coverage reporting.</p>

![Structured Planning](https://img.shields.io/badge/Query_Planning-Structured-0F766E?style=flat-square)
![Evidence](https://img.shields.io/badge/Evidence-Database_Backed-2563EB?style=flat-square)
![AI](https://img.shields.io/badge/AI-Gemini-6366F1?style=flat-square)

</div>

---

<div align="center">

![AI](https://img.shields.io/badge/AI-Gemini-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)
![Grounding](https://img.shields.io/badge/Grounding-Database_Evidence-0F766E?style=for-the-badge)
![Validation](https://img.shields.io/badge/Validation-Structured_References-6366F1?style=for-the-badge)

</div>

The AI assistant uses Gemini to interpret natural-language questions and generate answers from retrieved database evidence.

It does not generate arbitrary SQL or directly modify the database.

### Processing Pipeline

```mermaid
sequenceDiagram
    participant U as Brand Manager
    participant F as FastAPI
    participant P as Query Planner
    participant D as Analytics Database
    participant G as Gemini
    participant V as Answer Validator

    U->>F: Natural-language question
    F->>P: Question and dashboard filters
    P->>G: Generate structured query plan
    G-->>P: Query plan
    P->>P: Validate dates and filters
    P->>D: Retrieve deterministic evidence
    D-->>F: Metrics and supporting observations
    F->>G: Question and verified evidence
    G-->>V: Generated answer and references
    V->>V: Validate references and coverage
    V-->>U: Answer with supporting evidence
```

### Supported Questions

| Category | Example |
|---|---|
| Visibility | What is Peakfuel's visibility today? |
| Historical trends | How did protein bar visibility change this week? |
| Keyword analysis | Which keywords are declining? |
| Store analysis | Which stores have the lowest visibility? |
| Competitors | How does Peakfuel compare with competitors? |
| Other brands | What is Brawn's visibility? |
| Availability | Which products are out of stock in Pune? |
| Custom comparison | Compare November 1 and November 14. |
| Data quality | What happened to collection coverage on November 9? |

### Grounding and Reliability

The assistant uses:

- Structured query plans.
- Validated date ranges and filters.
- Shared deterministic analytics.
- Evidence identifiers.
- Citation consistency checks.
- Coverage warnings.
- Explicit unsupported-question handling.
- Bounded retries for transient model failures.

The API key is loaded from an environment variable and is not included in source code.

### Verified AI Examples

| Question | Verified Result |
|---|---|
| Peakfuel visibility on November 14 | 26.30% |
| Peakfuel visibility on November 1 | 31.31% |
| Change from November 1 to November 14 | -5.01 pp |
| Brawn visibility on November 14 | 29.21% |
| Protein bar visibility, November 8–14 | 27.08% |
| Previous seven-day protein bar visibility | 33.04% |
| Protein bar visibility change | -5.95 pp |
| November 9 complete-search coverage | 61.81% |

Percentage-point changes use unrounded underlying values.

### AI Limitations

Evidence references are validated structurally, but this does not guarantee that every generated statement is semantically correct.

Live testing identified occasional incomplete answers, incorrect stock-alert terminology, and transient provider failures.

For example, a Brawn stock answer correctly reported fourteen out-of-stock alerts and five conflicting alerts, but described them as products rather than product-store-day observations and omitted requested product names.

The assistant does not have evidence for revenue, sales, advertising expenditure, or return on advertising spend.

It should not infer those values.

The assistant depends on external Gemini availability, API access, and model response latency.

---

## 12. Installation and Setup

### Prerequisites

| Requirement | Tested Version |
|---|---|
| Python | 3.13.7 |
| Node.js | 24.19 |
| npm | 11.17 |
| Git | Installed |
| Gemini API key | Required for AI questions |

The following commands are intended for Windows Command Prompt.

### Step 1 — Python Environment

From the project root:

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pip check
```

A full environment snapshot is available in `requirements-lock.txt`.

### Step 2 — Configure the Backend

```cmd
if not exist part2_quickshelf\.env copy part2_quickshelf\.env.example part2_quickshelf\.env
```

Open `part2_quickshelf/.env` and configure:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.1-flash-lite
QUICKSHELF_API_URL=http://127.0.0.1:8765
```

Replace the placeholder with a valid Gemini API key.

The configured model must be available to the evaluator's Gemini account.

The conditional copy command prevents overwriting an existing environment configuration.

> [!TIP]
> The dashboard and deterministic analytics do not require a Gemini API key.
> Only the AI question-answering feature requires model access.

### Step 3 — Start the Mock API

Open a terminal in the project root:

```cmd
.venv\Scripts\activate
python part2_quickshelf\quickshelf_mock.py
```

The mock API runs on port 8765.

Leave this terminal running when executing the crawler.

### Step 4 — Run the Backend

Open another terminal in the project root:

```cmd
.venv\Scripts\activate
cd part2_quickshelf
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

### Step 5 — Run the Frontend

Open another terminal in the project root:

```cmd
cd part2_quickshelf\frontend
npm ci
npm run dev -- --port 5173 --strictPort
```

The frontend defaults to `http://127.0.0.1:8000`.

An optional `part2_quickshelf/frontend/.env` file can override this URL using `VITE_API_BASE_URL`.

The `part2_quickshelf/frontend/.env.example` file documents the configuration.

### Application Endpoints

| Service | Address |
|---|---|
| Dashboard | http://localhost:5173 |
| Backend API | http://127.0.0.1:8000 |
| Swagger Documentation | http://127.0.0.1:8000/docs |
| Backend Health | http://127.0.0.1:8000/api/health |
| QuickShelf Mock API | http://127.0.0.1:8765 |
| Mock API Health | http://127.0.0.1:8765/health |

### Step 6 — Explore the Existing Dataset

The collected QuickShelf SQLite database is intended to be included with the submission:

```text
part2_quickshelf/data/quickshelf.db
```

This allows the evaluator to explore the dashboard without waiting for a complete historical crawl.

### Backend API Reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Backend health |
| GET | `/api/metadata` | Available filters and date range |
| GET | `/api/dashboard` | Dashboard metrics and insights |
| GET | `/api/metrics` | Filtered historical metrics |
| GET | `/api/data-quality` | Collection coverage and failures |
| POST | `/api/ask` | Evidence-grounded AI questions |

---

## 13. Running the Crawler

With the mock API running, open a separate terminal from the project root.

### Initialize the Database

```cmd
.venv\Scripts\activate
cd part2_quickshelf
python database.py
python initialize_crawl.py
```

### Inspect Existing Progress

```cmd
python crawler.py --summary
```

### Run a Limited Batch

```cmd
python crawler.py --limit 20
```

### Run All Remaining Jobs

```cmd
python crawler.py
```

### Verify Collection Status

```cmd
python crawler.py --summary
python audit_data.py
```

### Test Restart Recovery

Interrupt an active crawl using `Ctrl+C` and restart:

```cmd
python crawler.py
```

Completed jobs are skipped, and interrupted jobs resume from committed checkpoints.

> [!CAUTION]
> When using the included database, the crawler will process remaining incomplete jobs rather than download all completed searches again.
>
> For a completely fresh collection, use a separate project copy with a new database so that the submitted historical dataset remains intact.

The mock API includes transient and persistent failure behavior, so request-attempt counts and execution times can vary between runs.

---

## 14. Automated Testing

<div align="center">

![Tests](https://img.shields.io/badge/Tests-133%2F133_Passed-059669?style=for-the-badge&logo=pytest&logoColor=white)
![Integrity](https://img.shields.io/badge/Data_Integrity-Verified-059669?style=for-the-badge)

</div>

### Run the Test Suite

From the project root:

```cmd
.venv\Scripts\activate
cd part2_quickshelf
python -m pytest test_validators.py test_ai_reliability.py test_analytics.py test_backend.py test_ai_extended.py -q
```

The explicit test file selection avoids running separate live Gemini connection utilities.

### Latest Recorded Test Results

| Test Suite | Tests Passed |
|---|---:|
| Response validation | 16 |
| AI reliability | 24 |
| Analytics | 38 |
| Backend API | 43 |
| Extended AI queries | 12 |
| **Total** | **133** |

### Test Coverage Areas

- Response identity validation
- Pagination consistency
- Missing result counts
- Invalid product positions
- Measured and unmeasured searches
- Valid empty searches
- Weighted visibility calculations
- Organic and sponsored calculations
- Percentage-point changes
- Stock observation conflicts
- Backend request validation
- Historical date filtering
- AI evidence references
- Explicit comparison periods
- Brand selection
- Coverage warnings
- Model failure handling

The backend integration tests use the collected historical database.

The automated AI reliability tests use mocked model behavior rather than requiring live Gemini calls.

Additional live AI tests were performed separately.

### Frontend Production Build

From the project root:

```cmd
cd part2_quickshelf\frontend
npm ci
npm run build
```

To preview the production build:

```cmd
npm run preview -- --host 127.0.0.1 --port 5173 --strictPort
```

Stop the frontend development server before starting the preview on the same port.

---

## 15. Engineering Decisions and Trade-offs

| Decision | Reason | Trade-off |
|---|---|---|
| SQLite | Simple, transactional local storage | Limited concurrent write scalability |
| Async HTTPX | Efficient network utilization | Requires concurrency and retry coordination |
| Pydantic validation | Reject inconsistent API responses | Additional validation overhead |
| Page-level checkpoints | Avoid repeated successful work | More detailed progress management |
| Deterministic analytics | Consistent, verifiable metrics | Requires explicit metric definitions |
| Structured AI planning | Restricts queries to supported operations | Some questions require clarification |
| Evidence references | Makes AI answers inspectable | Does not guarantee semantic accuracy |
| React and FastAPI | Clear frontend/backend separation | Requires two application processes |
| Local deployment | Straightforward evaluation | No hosted production infrastructure |

### SQLite Instead of PostgreSQL

SQLite provides a simple, self-contained submission with transactional writes and straightforward local reproduction.

PostgreSQL would be more suitable for multiple concurrent crawler processes and a production deployment.

### Asynchronous HTTP Instead of Sequential Requests

Bounded asynchronous requests improve throughput while maintaining controlled request rates.

The implementation avoids unbounded concurrency and aggressive retry loops.

### Page-Level Checkpointing

Persisting each validated page reduces repeated work after interruption.

This is more reliable than saving an entire search only after every page succeeds.

### Deterministic Analytics Instead of LLM Calculations

Visibility, availability, comparisons, and coverage are calculated in Python.

The language model interprets questions and explains retrieved evidence rather than independently calculating business metrics.

### Explicit Missing Data

Missing pages, valid empty searches, uncertain ranks, and unknown sponsorship classifications are represented differently.

This prevents collection failures from becoming misleading commercial insights.

### Local Application Instead of Hosted Deployment

The application is designed for straightforward local evaluation.

Production authentication, deployment infrastructure, and operational monitoring are outside the current implementation.

---

## 16. Scaling Strategy

### Proposed Production Workload

<div align="center">

<table>
<tr>
<td align="center" width="25%">
<h2>40</h2>
<b>Stores</b>
</td>
<td align="center" width="25%">
<h2>150</h2>
<b>Keywords</b>
</td>
<td align="center" width="25%">
<h2>4</h2>
<b>Crawls per Day</b>
</td>
<td align="center" width="25%">
<h2>24,000</h2>
<b>Daily Search Jobs</b>
</td>
</tr>
</table>

</div>

```text
40 stores × 150 keywords × 4 crawls per day
= 24,000 search jobs per day
```

With up to three pages per search:

```text
24,000 × 3 = 72,000 page requests per day
```

With up to eight products per page:

```text
72,000 × 8 = 576,000 listing observations per day
```

These are upper-bound estimates before retries.

At ten requests per second, 72,000 page requests would require a theoretical minimum of two hours of request dispatch time.

Actual completion time would depend on latency, concurrency, retries, provider rate limits, and infrastructure capacity.

### Proposed Production Architecture

```mermaid
flowchart TD
    A["Scheduled Crawl Runs"] --> B["Durable Job Queue"]
    B --> C["Distributed Workers"]
    C --> D["Shared Rate Limiter"]
    D --> E["Retail API"]
    E --> F["Response Validation"]
    F --> G[("PostgreSQL")]
    F --> H[("Raw Response Object Storage")]
    G --> I["Analytics Aggregation"]
    I --> J[("Analytics Cache")]
    J --> K["Dashboard API"]
    K --> L["Brand Intelligence Dashboard"]
    G --> M["Evidence Retrieval"]
    M --> N["AI Assistant"]
    N --> L
    C --> O["Monitoring and Alerts"]
    F --> P["Dead Letter Queue"]

    classDef process fill:#134e4a,stroke:#14b8a6,color:#ffffff
    classDef storage fill:#1e3a8a,stroke:#60a5fa,color:#ffffff
    classDef monitoring fill:#78350f,stroke:#f59e0b,color:#ffffff
    classDef ai fill:#312e81,stroke:#818cf8,color:#ffffff

    class A,B,C,D,E,F,I,K,L process
    class G,H,J storage
    class O,P monitoring
    class M,N ai
```

### Proposed Production Improvements

- PostgreSQL for concurrent transactional storage.
- Durable job queue with distributed workers.
- Unique crawl-run identifiers for multiple daily snapshots.
- Distributed rate limiting.
- Job leases and worker heartbeats.
- Idempotent page persistence.
- Object storage for raw response archives.
- Date-partitioned historical tables.
- Precomputed analytics and cached dashboard queries.
- Monitoring for latency, coverage, retries, and data drift.
- Dead-letter handling for persistent failures.
- API authentication and secret management.
- Retention policies for historical data.
- Stronger AI answer verification and evaluation.

The existing database identifies jobs by store, keyword, and day.

Supporting four daily crawls requires adding a crawl-run identifier or snapshot timestamp to the job and result keys.

> [!NOTE]
> The production architecture described here is a proposed extension, not an implemented distributed system.

---

## 17. Known Limitations and Deliberately Omitted Work

### Zepto

- Standalone API collection was blocked by a WAF challenge.
- Browser-captured API responses were used as a fallback.
- Exact delivery address and PIN verification is incomplete.
- Nine search combinations have incomplete pagination.
- Sponsorship classifications could not be verified.
- Some positions and timestamps remain unknown.
- No search combination meets every completeness criterion.
- Automated Zepto rate limits and retry behavior could not be measured.
- Original HAR files are excluded for privacy and size reasons.

### QuickShelf

- Fifty-five searches remain partially collected because of persistent HTTP 502 responses.
- Only one active crawler process is supported.
- Request attempts interrupted before logging may not appear in the audit history.
- Store-level traffic weights are unavailable.
- First-screen visibility is not equivalent to actual customer impressions, sales, or revenue.

### AI Assistant

- External model access and latency can vary.
- Structural evidence validation does not guarantee complete semantic accuracy.
- Some stock answers require more precise terminology and detail.
- Complex questions may require clarification.
- Production-grade semantic verification and comprehensive adversarial evaluation are not implemented.

### Production Infrastructure

Distributed crawling, authentication, hosted deployment, and production monitoring were deliberately omitted to prioritize a working and verifiable local implementation.

---

## 18. AI Collaboration and Engineering Corrections

AI assistance was used throughout development for architecture discussion, implementation, debugging, test design, and documentation.

The implementation was repeatedly checked against actual command outputs, API responses, database results, and browser behavior.

### Development Corrections

| Issue Identified | Engineering Response |
|---|---|
| Possible cross-location contamination | Recaptured four affected search combinations and validated store identifiers |
| File modification times used as capture timestamps | Recovered actual timestamps through HAR content matching |
| Ambiguous capture timestamps | Left unavailable timestamps blank |
| Unverified advertising metadata | Preserved unknown sponsorship classifications |
| AI confused full-search coverage with usable first screens | Improved evidence structure and coverage instructions |
| Unsupported competitor advertising inference | Added comparison evidence and stricter answer constraints |
| AI returned unavailable evidence identifiers | Provided dynamic permitted identifiers and retained strict validation |
| Incorrect stock-alert terminology | Documented remaining semantic accuracy limitations |

### Conversation Records

Conversation records and development evidence are intended to be included in:

```text
ai_chat_logs/
```

These records document the development process, AI-generated suggestions, verification steps, corrections, and unresolved limitations.

Sensitive credentials and browser session information must be redacted before sharing those records.

---

## 19. Repository Structure

The following shows the main implementation and deliverable files rather than every development utility.

```text
netr-founding-engineer/
│
├── README.md
├── requirements.txt
├── requirements-lock.txt
├── .gitignore
│
├── docs/
│   └── screenshots/
│       ├── dashboard-overview.png
│       ├── performance-analytics.png
│       ├── keyword-store-analysis.png
│       ├── stock-alerts.png
│       ├── data-quality.png
│       └── ai-assistant.png
│
├── part1_zepto/
│   ├── discovery_notes.md
│   ├── methodology.md
│   ├── test_api.py
│   ├── extract_har.py
│   ├── extract_recaptures.py
│   ├── parser.py
│   ├── recover_timestamps.py
│   ├── sanitize_samples.py
│   ├── validate_data.py
│   ├── verify_samples.py
│   ├── verify_stores.py
│   ├── sample_responses/
│   └── output/
│       ├── zepto_products.csv
│       ├── coverage_report.json
│       ├── capture_timestamps.json
│       └── sponsorship_audit.txt
│
├── part2_quickshelf/
│   ├── .env.example
│   ├── quickshelf_mock.py
│   ├── config.py
│   ├── database.py
│   ├── initialize_crawl.py
│   ├── api_client.py
│   ├── validators.py
│   ├── storage.py
│   ├── crawler.py
│   ├── audit_data.py
│   ├── analytics.py
│   ├── insights.py
│   ├── ai_client.py
│   ├── ai_planner.py
│   ├── ai_evidence.py
│   ├── ai_assistant.py
│   ├── ai_routes.py
│   ├── main.py
│   ├── data_quality_report.md
│   │
│   ├── data/
│   │   └── quickshelf.db
│   │
│   ├── test_validators.py
│   ├── test_analytics.py
│   ├── test_backend.py
│   ├── test_ai_reliability.py
│   ├── test_ai_extended.py
│   │
│   └── frontend/
│       ├── .env.example
│       ├── package.json
│       ├── package-lock.json
│       ├── vite.config.js
│       └── src/
│           ├── App.jsx
│           ├── App.css
│           ├── api.js
│           ├── AskAssistant.jsx
│           └── index.css
│
└── ai_chat_logs/
```

Private environment files, virtual environments, dependency directories, original HAR captures, and local backup directories are excluded from version control.

---

## 20. Conclusion

The QuickShelf implementation demonstrates reliable historical collection, restart recovery, response validation, transparent coverage reporting, deterministic analytics, a functional brand intelligence dashboard, and an evidence-grounded AI assistant.

The Zepto investigation produced a structured dataset of 3,709 observed product listings, with explicit documentation of collection restrictions and data uncertainty.

The submission prioritizes verifiable engineering results over unsupported claims of completeness.

---

<div align="center">

### Engineering Principles

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=18&pause=1500&color=14B8A6&center=true&vCenter=true&width=600&lines=Reliability+First;Transparency+by+Design;Data+Integrity+Matters;Engineering+for+Scale" alt="Engineering principles"/>

<br/>

**Reliability · Transparency · Data Integrity · Scalability**

<br/>

### Developed by Nihell S

**Computer Science and Engineering — Artificial Intelligence**

[![Portfolio](https://img.shields.io/badge/Portfolio-Visit_Website-0F766E?style=for-the-badge&logo=vercel&logoColor=white)](https://nihell-portfolio.vercel.app)
[![GitHub](https://img.shields.io/badge/GitHub-nihells-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/nihells)

<br/>

**Netr — Founding Engineer Take-Home Assignment**

<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&color=0:14B8A6,50:115E59,100:0F172A&height=130&section=footer"/>

</div>