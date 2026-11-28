<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0F172A,50:0F766E,100:14B8A6&height=220&section=header&text=AI%20Collaboration&fontSize=45&fontColor=FFFFFF&animation=fadeIn&fontAlignY=38&desc=Netr%20Founding%20Engineer%20Take-Home&descAlignY=60" width="100%"/>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=20&pause=1000&color=14B8A6&center=true&vCenter=true&width=700&lines=Human+Judgment+%2B+AI+Assistance;Build.+Test.+Verify.+Improve.;Transparent+Engineering+Decisions" />

<br/>

![AI Assisted](https://img.shields.io/badge/Development-AI%20Assisted-0F766E?style=for-the-badge)
![Tests](https://img.shields.io/badge/Automated%20Tests-133%20Passed-22C55E?style=for-the-badge)
![Documentation](https://img.shields.io/badge/Engineering-Transparent-2563EB?style=for-the-badge)
![Security](https://img.shields.io/badge/Privacy-Redaction%20Required-F59E0B?style=for-the-badge)

<br/>

**Development conversations, engineering decisions, debugging,
verification and lessons learned.**

[Main Repository](../README.md)

</div>

---

## 01 · Overview

This directory is dedicated to AI-assisted development
records for the **Netr Founding Engineer Take-Home Assignment**.

AI was used as a collaborative engineering tool throughout
the project, supporting implementation, debugging,
architecture decisions and technical verification.

The objective was not simply to generate code, but to build
a working system whose behavior could be independently
tested and explained.

---

## 02 · Development Philosophy

<table>
<tr>
<td align="center" width="25%">

### Understand

Interpret requirements and identify constraints.

</td>
<td align="center" width="25%">

### Build

Implement practical engineering solutions.

</td>
<td align="center" width="25%">

### Verify

Validate behavior using actual evidence.

</td>
<td align="center" width="25%">

### Improve

Correct mistakes and document limitations.

</td>
</tr>
</table>

---

## 03 · AI-Assisted Engineering Workflow

```mermaid
flowchart TD
    A[Assignment Requirements] --> B[Technical Discussion]
    B --> C[Architecture and Implementation]
    C --> D[Local Execution]
    D --> E[Tests and Actual Results]
    E --> F{Verification Passed?}
    F -->|No| G[Investigate and Correct]
    G --> C
    F -->|Yes| H[Document Decisions]
    H --> I[Final Deliverables]

    style A fill:#0F172A,color:#FFFFFF
    style C fill:#0F766E,color:#FFFFFF
    style G fill:#B45309,color:#FFFFFF
    style I fill:#15803D,color:#FFFFFF
```

---

## 04 · Development Areas

| Area | AI Collaboration Scope |
|---|---|
| Assignment Analysis | Requirements, constraints and implementation planning |
| Zepto Collection | Endpoint discovery, response parsing and collection limitations |
| QuickShelf Crawler | Pagination, retries, rate limiting and checkpoint recovery |
| Database | SQLite schema, transactions and integrity checks |
| Analytics | Weighted visibility, stock availability and competitor comparisons |
| AI Assistant | Query planning, evidence retrieval and response validation |
| Frontend | Dashboard design, charts, filters and assistant interface |
| Testing | Automated tests, debugging and reproducibility |
| Documentation | Architecture, setup instructions and known limitations |
| Security | Credential scanning and submission preparation |

---

## 05 · Engineering Corrections

AI-generated suggestions were not automatically treated
as correct.

Implementation decisions were revised whenever actual
responses, tests or application behavior contradicted
an earlier assumption.

Examples include:

### Zepto API Access

Direct HTTP requests encountered a web application
firewall challenge.

Instead of bypassing the challenge or fabricating data,
the collection approach was adjusted to use legitimate
browser-captured API responses.

The resulting limitation is documented in the project.

### Sponsorship Classification

Available response metadata did not provide sufficient
evidence to confidently classify sponsored placements.

Unknown sponsorship values were preserved rather than
incorrectly labeling products as organic.

### Location Validation

Cross-location store inconsistencies were identified
during data verification.

Affected searches were recaptured and validated again.

### AI Evidence Validation

AI-generated answers occasionally contained unsupported
interpretations or invalid evidence references.

The evidence retrieval and answer validation logic
was strengthened to reduce unsupported claims.

### Data Completeness

Incomplete later-page responses were distinguished
from valid first-screen measurements.

Missing data was not silently converted into zero.

### Frontend Behavior

Dashboard scrolling, filter changes, loading states
and production build behavior were tested and corrected
during local execution.

---

## 06 · Verification Evidence

<div align="center">

<table>
<tr>
<td align="center" width="33%">

<h2>133</h2>

Automated Tests Passed

</td>
<td align="center" width="33%">

<h2>2,016</h2>

Historical Search Jobs

</td>
<td align="center" width="33%">

<h2>39,496</h2>

QuickShelf Listing Records

</td>
</tr>
<tr>
<td align="center">

<h2>3,709</h2>

Zepto Listing Records

</td>
<td align="center">

<h2>100%</h2>

QuickShelf First-Screen Coverage

</td>
<td align="center">

<h2>97.27%</h2>

Complete Search Coverage

</td>
</tr>
</table>

</div>

Verification was performed using:

- Actual API responses.
- Terminal execution results.
- Database integrity checks.
- Automated Python tests.
- Frontend production builds.
- Browser-based application testing.
- Fresh dependency installations.
- Isolated crawler reproduction.

These results do not imply that every requirement
was fully satisfied or that every AI answer was correct.

---

## 07 · Conversation Records

This directory is intended to contain genuine
development conversations associated with the assignment.

Conversation records may cover:

- Initial requirements and implementation planning.
- Zepto endpoint discovery and data collection.
- QuickShelf crawler and database development.
- Analytics and AI assistant implementation.
- Frontend development and debugging.
- Testing, corrections and final verification.

Only conversation files actually included in this
directory constitute the submitted conversation records.

No reconstructed or fabricated conversations are used
as substitutes for original development logs.

---

## 08 · Privacy and Security

Before submission, conversation records must be reviewed
for sensitive or unrelated information.

Information requiring redaction includes:

- API keys and access tokens.
- Browser authentication cookies.
- Session and device identifiers.
- CSRF and web application firewall tokens.
- Private credentials.
- Unrelated personal information.

Redactions are represented using:

`[REDACTED]`

The surrounding technical discussion should remain
unchanged wherever possible.

---

## 09 · Transparency and Limitations

AI assistance supported implementation and engineering
reasoning throughout the assignment.

However:

- AI-generated suggestions required independent validation.
- Some suggestions were corrected after execution.
- External API restrictions limited direct Zepto collection.
- Sponsorship and timestamp information remained incomplete.
- Some QuickShelf searches contained persistent later-page failures.
- AI-generated answers may still contain interpretation errors.

These limitations are documented rather than concealed.

The source code, collected data, test results and
application behavior remain the primary evidence of
implementation correctness.

---

## 10 · Related Project Documentation

| Document | Description |
|---|---|
| [Main README](../README.md) | Architecture, setup and project overview |
| [Zepto Methodology](../part1_zepto/methodology.md) | Collection approach and limitations |
| [Zepto Discovery Notes](../part1_zepto/discovery_notes.md) | Endpoint discovery observations |
| [QuickShelf Data Quality](../part2_quickshelf/data_quality_report.md) | Coverage and validation results |
| [Dashboard Screenshots](../docs/screenshots/) | Application interface evidence |

---

<div align="center">

### Engineering with Transparency

**AI-Assisted · Evidence-Driven · Independently Tested**

Developed for the Netr Founding Engineer Take-Home Assignment.

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0F172A,50:0F766E,100:14B8A6&height=120&section=footer" width="100%"/>

</div>