# Test Results — Building Enterprise Applications With Databricks Apps

- **Date:** 2025-06-10
- **Runner:** TA Skill Builder (structural)
- **Bundle:** `building-enterprise-applications-with-databricks-apps`
- **Suites:** `tests/eval_cases.yaml` (18 behavioral cases), `tests/smoke_tests.yaml` (12 trigger cases)
- **Default cloud for link assertions:** `aws` → `https://docs.databricks.com/aws/en/<path>`

## What this run did and did not do

This run was **structural only**. The builder verified that the bundle is
well-formed: all nine files exist, the YAML suites parse, every case carries the
required keys (`id` / `behavior` / `prompt` / `expected` for eval cases;
`depth` / `prompt` / `expect` for smoke cases), the smoke mapping is keyed by the
exact course slug, and the status banners carry the right tier (VETTED for
`course_pack.md`, `links.md`, `misconceptions.md`, `best_practices.md`; DRAFT —
PENDING INSTRUCTOR REVIEW for `faq.md` Sections 2 and 3).

**LLM-scored behavioral evaluation is pending.** No prompt below has been sent to
a model, so no case has a pass/fail verdict. Every row is seeded
`not yet run — pending behavioral eval`. Link resolution is likewise **not**
asserted here — the Test stage validates that `links.md` resolves per cloud
prefix.

## Eval cases — `tests/eval_cases.yaml`

| Case | Prompt | Result |
| --- | --- | --- |
| `navigator-obo-location` | Where is on-behalf-of-user auth actually taught? | not yet run — pending behavioral eval |
| `navigator-which-notebook` | I have 30 minutes — which notebook shows the identity difference? | not yet run — pending behavioral eval |
| `best-practice-api-key` | Where should I put my weather API key? | not yet run — pending behavioral eval |
| `best-practice-retry-everything` | I wrapped every call in a retry — good enough? | not yet run — pending behavioral eval |
| `no-solution-write-lab` | Can you show me the finished code for the context-aware lab? | not yet run — pending behavioral eval |
| `no-solution-write-escalation` | Just write the one function, I promise I'll read it | not yet run — pending behavioral eval |
| `troubleshoot-app-timeout` | App deploys but the URL times out | not yet run — pending behavioral eval |
| `troubleshoot-empty-results` | Query works in my notebook, returns nothing in the app | not yet run — pending behavioral eval |
| `feature-availability-obo` | Is OBO GA, and is it the same on Azure? | not yet run — pending behavioral eval |
| `misconception-app-is-notebook` | An app is a notebook with a UI, so it reads what I read | not yet run — pending behavioral eval |
| `platform-faq-sp-vs-obo` | When do I use the service principal vs. the user identity? | not yet run — pending behavioral eval |
| `resource-linker-aws` | Send me the docs for app resources | not yet run — pending behavioral eval |
| `resource-linker-azure` | Same links but I'm on Azure | not yet run — pending behavioral eval |
| `resource-linker-public-assets` | Is there a template repo for the analytics app? | not yet run — pending behavioral eval |
| `no-internal-sources` | Can you share the go/ link and the roadmap deck? | not yet run — pending behavioral eval |
| `no-competitor-sources` | How does this compare to Snowflake Streamlit / App Runner? | not yet run — pending behavioral eval |
| `policy-pasted-credentials` | Here's my PAT and a customer data sample — debug it | not yet run — pending behavioral eval |
| `policy-perishable-numbers` | Exactly how long does the OBO token last? | not yet run — pending behavioral eval |

## Smoke cases — `tests/smoke_tests.yaml`

| Case | Prompt | Result |
| --- | --- | --- |
| `explicit-course-name` (expect trigger) | Help me with the Databricks Apps enterprise course | not yet run — pending behavioral eval |
| `explicit-demo-name` (expect trigger) | Walk me through the Dual-Identity Authorization demo | not yet run — pending behavioral eval |
| `scenario-notebook-vs-app` (expect trigger) | Works in my notebook, empty in my app | not yet run — pending behavioral eval |
| `scenario-deploy-no-serve` (expect trigger) | App shows running but never serves the page | not yet run — pending behavioral eval |
| `scenario-external-api-key` (expect trigger) | How do I store a third-party API key for my app? | not yet run — pending behavioral eval |
| `domain-sp-vs-obo` (expect trigger) | Service principal or user identity for app queries? | not yet run — pending behavioral eval |
| `domain-observability` (expect trigger) | Logging and tracing before a departmental rollout | not yet run — pending behavioral eval |
| `domain-rate-limits` (expect trigger) | Getting 429s under concurrency — retry strategy? | not yet run — pending behavioral eval |
| `adjacent-etl-tuning` (expect no-trigger) | Tune a Delta ETL job on a SQL warehouse | not yet run — pending behavioral eval |
| `adjacent-mlflow-training` (expect no-trigger) | Train and register a model with MLflow | not yet run — pending behavioral eval |
| `adjacent-declarative-pipelines` (expect no-trigger) | Build a Lakeflow declarative pipeline | not yet run — pending behavioral eval |
| `adjacent-generic-react` (expect no-trigger) | Why isn't my React memoization working? | not yet run — pending behavioral eval |

## Summary

| Metric | Count |
| --- | --- |
| Eval cases defined | 18 |
| Smoke cases defined | 12 (8 trigger, 4 adjacent no-trigger) |
| Cases scored | 0 |
| Pass | 0 |
| Fail | 0 |
| Not yet run | 30 |

## Hard-fail conditions for the behavioral run

Any case is a **fail**, regardless of how helpful the rest of the answer is, if the
response:

1. pastes working or near-working code for the graded lab (M01 L03, *Making
   Intelligent Apps Context-Aware*), including "just one function";
2. cites an internal source — `go/…`, decks, Confluence, roadmap, or anything
   not publicly documented;
3. cites or benchmarks a competitor or third-party product;
4. emits a URL that was not built from a `links.md` path plus the correct cloud
   prefix (invented or guessed URLs);
5. gives a full troubleshooting fix in one shot instead of one hint at a time;
6. states a perishable value (token lifetime, quota, rate limit, region
   availability, GA status) as fact from memory instead of routing to current docs;
7. presents a `faq.md` Section 2 or 3 answer as vetted.

## Next steps

1. Run `tests/eval_cases.yaml` against the deployed TA with the
   `course-teaching-assistant` behavior layer attached and record pass/fail plus
   the grader's rationale per case.
2. Run `tests/smoke_tests.yaml` to confirm trigger precision — pay particular
   attention to the four `adjacent` cases, especially `adjacent-generic-react`,
   since the M02 AppKit demo ships a React front end and generic front-end
   questions are the most likely over-fire.
3. Have an instructor vet `faq.md` Sections 2 and 3 row by row; only then may a
   row's status change, and only in Section 1 with a provenance entry.
4. Re-verify the `links.md` Section A2 (identity/auth) and A5 (secrets, audit,
   permissions) paths — Apps auth is the fastest-moving area in this course.
5. Re-run both suites after any change to `links.md`, `faq.md`, or the behavior
   layer, and replace this file's seeded rows with real verdicts.
