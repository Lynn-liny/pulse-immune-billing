# Pulse Immune Billing

Healthcare data pipeline for the ABI / Pulse Hackathon.

This project identifies patients who may be ready for Medicare Part B wound care billing. It is intentionally designed as **decision support**, not automated decision making.

## Core Philosophy

> We use the least expensive level of intelligence necessary.

The pipeline acts like an immune system:

1. Collect signals from many sources.
2. Recognize deterministic patterns first.
3. Cross-check evidence across coverage, diagnoses, notes, and assessments.
4. Accumulate confidence.
5. Escalate only when evidence is missing, conflicting, or ambiguous.

The goal is not to make messy data look clean. The goal is to make uncertainty visible, structured, and actionable for billing staff.

## What This Solves

Wound care billing under Medicare Part B requires clear evidence:

- Active Medicare Part B coverage
- Active wound evidence
- Wound type
- Wound stage for pressure ulcers
- Wound location
- Length, width, and depth measurements
- Drainage amount

The official API intentionally simulates a real healthcare integration:

- Messy clinical notes
- Multiple patient identifiers
- Structured and unstructured wound data
- HTTP 429 rate limits
- Occasional failures

## Routing Output

The dashboard uses business-friendly routing labels:

| Route | Meaning |
|---|---|
| Ready to Bill | Strong evidence is present and complete |
| Need More Information | The patient may qualify, but required fields are missing |
| Needs Human Review | Evidence is ambiguous, conflicting, or extraction confidence is low |
| Not Eligible | Reliable evidence shows the patient is outside the billing workflow |

## Architecture

```text
hackathon_project/
|
├── main.py
│   └── Run full pipeline
|
├── config.py
│   └── API url, retry settings, thresholds
|
├── api/
│   ├── client.py
│   │   └── Fetch patient data from Mock API
│   └── retry.py
│       └── Handle rate limit / timeout / failed requests
|
├── cache/
│   └── local_cache.py
│       └── Save fetched data so we do not call API again
|
├── extraction/
│   ├── rule_parser.py
│   │   └── Simple rule-based extraction
│   ├── regex_parser.py
│   │   └── Extract stage, wound size, location
│   └── llm_parser.py
│       └── Only used for messy / ambiguous notes
|
├── validation/
│   └── validator.py
│       └── Check missing fields, conflicts, confidence score
|
├── decision/
│   └── engine.py
│       └── Output Ready to Bill / Need More Info / Human Review
|
├── output/
│   ├── results.csv
│   └── results.json
|
├── dashboard/
│   ├── index.html
│   ├── app.js
│   ├── styles.css
│   └── app.py
│       └── Optional Streamlit dashboard for billing staff
|
└── utils/
    ├── logger.py
    └── helpers.py
```

## Data Flow

```text
Mock API
   |
   v
api/client.py
   |
   v
api/retry.py
   |
   v
cache/local_cache.py
   |
   v
extraction/rule_parser.py
   |
   v
extraction/regex_parser.py
   |
   v
Low confidence?
   |
   ├── No ──> validation/validator.py
   |
   └── Yes ─> extraction/llm_parser.py
                    |
                    v
              validation/validator.py
                    |
                    v
              decision/engine.py
                    |
                    v
          output/results.csv or json
                    |
                    v
              dashboard/
```

## Low-Compute Strategy

The project avoids sending every patient to an LLM.

```text
Rules first
Regex second
LLM only for ambiguous cases
Human review when evidence is still incomplete
```

This is cheaper, faster, more explainable, and closer to a real production healthcare workflow.

## Run The Demo

Generate patient routing output from the included synthetic sample:

```bash
python3 main.py --sample
```

Start the dashboard:

```bash
python3 -m http.server 8787 --bind 127.0.0.1 --directory dashboard
```

Open:

```text
http://127.0.0.1:8787
```

## Optional: Run Against Official API

The official API base URL is:

```text
https://hackathon.prod.pulsefoundry.ai
```

Network mode:

```bash
python3 main.py --api
```

Quick API smoke test:

```bash
python3 main.py --api --facility 101 --limit 5
```

The API client handles:

- HTTP 429
- `Retry-After`
- Retry with backoff
- Local response cache
- Per-patient failures without crashing the whole run

## Presentation Story

1. This is not an AI demo. It is a healthcare data engineering and decision support system.
2. We do not hide missing data. Missing information becomes an actionable next step.
3. We use the lowest-cost intelligence that can solve each subproblem.
4. The pipeline is modular enough to support future eligibility modules such as dentistry, therapy, podiatry, or wound care.

Suggested line:

```text
We designed the codebase as a lightweight modular pipeline. Each module has one responsibility: API fetching, retry and caching, low-cost extraction, LLM fallback, validation, decision support, and dashboard. This keeps the hackathon solution simple, but the same structure can later scale into a big-data pipeline.
```
