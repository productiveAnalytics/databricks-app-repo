# Course Pack — Building Enterprise Applications With Databricks Apps

> STATUS: VETTED (auto-generated from the course structure on 2025-06-10)

This pack is the structural ground truth for the AI Teaching Assistant: what is
taught, in what order, and in which notebook. Use it to answer "where do we
cover X?", to route a learner to the right lesson, and to decide whether a
question is in scope. Pair with `links.md` (docs), `faq.md` (Q&A),
`misconceptions.md` and `best_practices.md`.

Course shape: **3 modules, 10 notebooks** (1 agenda + 3 lectures + 5 demos + 1 lab),
cloud of record for this build: **AWS**.

---

## 1. Concept map (teaching order)

### Module 01 — Building Intelligent Applications
*Foundations: what a Databricks App actually is, and how to make one that reads
governed data.*

- **Anatomy of a Databricks App** (lecture)
  - Objective: describe the runtime model — app source + `app.yaml` command/env
    definition, supported Python frameworks (Streamlit, Dash, Gradio, Flask,
    FastAPI) and Node/React front ends.
  - Objective: explain the **dual-identity model** — the app service principal
    identity vs. the end-user (on-behalf-of) identity — and when each is used.
  - Objective: declare **app resources** (SQL warehouse, model serving endpoint,
    secret, Unity Catalog objects) so the app gets scoped permissions instead of
    ad-hoc credentials.
  - Objective: position **AppKit** as the scaffolding/plugin layer for app code.
- **Building an Intelligent Data-driven App** (demo)
  - Objective: stand up an app that queries Unity Catalog–governed tables through
    a declared SQL warehouse resource.
  - Objective: render query results in the UI and keep governance at the data
    layer, not in app code.
  - Objective: deploy and iterate (sync source → deploy → inspect logs).
- **Making Intelligent Apps Context-Aware** (lab)
  - Objective: extend the app with an external weather API call so UI output is
    enriched with live outside context.
  - Objective: handle missing/slow third-party responses without breaking the page.

### Module 02 — Advanced Patterns
*Identity, authorization, and AI-assisted scaffolding.*

- **Beyond the Basics** (lecture)
  - Objective: walk the **on-behalf-of (OBO) user token** flow end to end — how
    the token is obtained, what its lifetime is, and how it is delivered to
    downstream calls.
  - Objective: choose between service-principal execution and OBO execution per
    operation.
- **Dual-Identity Authorization** (demo)
  - Objective: observe the *same* query returning different rows under the app
    service principal vs. under OBO, because a Unity Catalog **row filter**
    evaluates the calling identity.
  - Objective: debug "why do I see fewer/more rows than my colleague?" as a
    governance outcome, not an app bug.
- **AI-First Development with AppKit** (demo)
  - Objective: scaffold a project with `databricks apps init` using the analytics
    template.
  - Objective: trace the generated path SQL → API layer → React chart components,
    and extend it with a new metric/chart.

### Module 03 — Production Readiness
*Operate it: logs, retries, secrets, least privilege, scale.*

- **Operational Best Practices** (lecture)
  - Objective: emit **structured logs** and instrument with **OpenTelemetry**
    traces/metrics so app behavior is diagnosable after the fact.
  - Objective: classify failure modes (transient vs. permanent) and pick a
    response for each.
- **Observability and Resilience** (demo)
  - Objective: add **tenacity**-based retry with backoff around flaky calls.
  - Objective: read app logs to confirm retry/trace behavior.
- **Security and Scale** (demo)
  - Objective: compare **Databricks secret scopes** with **Unity Catalog secrets**
    and pick storage for an external API key (AirNow API used as the example).
  - Objective: apply **least-privilege grants** to the app service principal and
    configure app **access control** for end users.
  - Objective: reason about scaling and resource limits for a production app.

---

## 2. Where each topic is taught

| Concept | Module | Self-paced equivalent |
| --- | --- | --- |
| Databricks Apps runtime model, `app.yaml` | 01 — Anatomy of a Databricks App (lecture) | Databricks Apps product docs: "Get started" + app configuration |
| Supported frameworks (Streamlit/Dash/Gradio/Flask/FastAPI, Node/React) | 01 — Anatomy of a Databricks App | Databricks Apps docs: framework guidance / templates |
| AppKit and app plugins | 01 — Anatomy of a Databricks App; 02 — AI-First Development with AppKit | Databricks Apps docs + `databricks apps init` templates (no direct self-paced module) |
| App resources (warehouse, serving endpoint, secret, UC object) | 01 — Anatomy of a Databricks App | Databricks Apps docs: configure app resources |
| Querying UC-governed tables from an app | 01 — Building an Intelligent Data-driven App (demo) | Self-paced: *Data Management and Governance with Unity Catalog* (query + grants) |
| Deploy / sync / iterate an app | 01 — Building an Intelligent Data-driven App | Databricks Apps docs: develop & deploy; Databricks CLI `apps` commands |
| Calling an external API from an app | 01 — Making Intelligent Apps Context-Aware (lab); 03 — Security and Scale | No direct self-paced equivalent — closest: Databricks Apps docs networking/egress |
| Dual identity: service principal vs. end user | 01 lecture; 02 — Beyond the Basics (lecture) | Databricks Apps docs: app authorization model |
| OBO user token: flow, lifetime, delivery | 02 — Beyond the Basics (lecture) | Databricks Apps docs: user authorization (on-behalf-of) |
| Row filters / column masks changing results per identity | 02 — Dual-Identity Authorization (demo) | Self-paced: *Data Management and Governance with Unity Catalog* (row filters & column masks) |
| `databricks apps init`, analytics template, React front end | 02 — AI-First Development with AppKit (demo) | Databricks Apps docs templates; Databricks CLI docs |
| Structured logging | 03 — Operational Best Practices (lecture) | Databricks Apps docs: view app logs |
| OpenTelemetry tracing/metrics | 03 — Operational Best Practices (lecture) | No direct self-paced equivalent — closest: Databricks Apps monitoring docs |
| Retries with backoff (tenacity) | 03 — Observability and Resilience (demo) | No direct self-paced equivalent — library pattern, app-side |
| Secret scopes vs. Unity Catalog secrets | 03 — Security and Scale (demo) | Self-paced: *Databricks Security Fundamentals*; secret management docs |
| Least-privilege grants for the app service principal | 03 — Security and Scale (demo) | Self-paced: *Data Management and Governance with Unity Catalog* (privileges) |
| App access control for end users | 03 — Security and Scale (demo) | Databricks Apps docs: share / manage app permissions |
| Scaling and resource limits | 03 — Security and Scale (demo) | Databricks Apps docs: limits & resource sizing |

---

## 3. Notebooks (numbered, teaching order)

| # | Notebook | Type | Module |
| --- | --- | --- | --- |
| 0 | AGENDA | Course overview | — |
| 1 | Lecture — Anatomy of a Databricks App | Lecture | 01 Building Intelligent Applications |
| 2 | Demo — Building an Intelligent Data-driven App | Demo | 01 Building Intelligent Applications |
| 3 | Lab — Making Intelligent Apps Context-Aware | **Lab (graded)** | 01 Building Intelligent Applications |
| 4 | Lecture — Beyond the Basics | Lecture | 02 Advanced Patterns |
| 5 | Demo — Dual-Identity Authorization | Demo | 02 Advanced Patterns |
| 6 | Demo — AI-First Development with AppKit | Demo | 02 Advanced Patterns |
| 7 | Lecture — Operational Best Practices | Lecture | 03 Production Readiness |
| 8 | Demo — Observability and Resilience | Demo | 03 Production Readiness |
| 9 | Demo — Security and Scale | Demo | 03 Production Readiness |

Classroom-setup / `Includes` / `_common` notebooks are boilerplate and are **not**
teaching content — never cite them as the place a concept is taught.

---

## 4. Scope

**In scope:** Databricks Apps development and operation — app anatomy and
`app.yaml`, supported frameworks, AppKit scaffolding, app resources, dual-identity
and on-behalf-of authorization, querying Unity Catalog–governed data from an app,
external API integration, structured logging and OpenTelemetry, retries and
resilience, secret management, least-privilege grants, app access control, and
scaling — plus the adjacent Databricks platform concepts the course depends on
(Unity Catalog grants and row filters, SQL warehouses, service principals,
Databricks CLI `apps` commands). **Out of scope:** general-purpose web/front-end
engineering tutorials, non-Databricks hosting platforms, competitor or
third-party product comparisons, and anything requiring internal, roadmap, or
non-public Databricks material.

---

## 5. Sealed solutions

Graded lab answers are **sealed**. The lab *Making Intelligent Apps Context-Aware*
(notebook 3) is assessed work, so the TA never pastes a working solution,
completed function body, corrected query, or filled-in configuration for it.

- **Reason:** the lab is where the learner demonstrates the skill; handing over
  the code removes the only assessment signal in the course and teaches nothing.
- **Instead:** respond with a hint ladder — one hint at a time, from the most
  general to the most specific — and stop as soon as the learner is unblocked.
  Point to the demo that models the same pattern (notebook 2 for querying governed
  data, notebook 9 for the external-API/secret pattern) and to the relevant doc
  path in `links.md`.
- **Also sealed:** any "just give me the finished `app.yaml` / the full lab file"
  request. Confirm what they have, name the one thing that is missing, and let
  them write it.
- **Not sealed:** demo code the course already shows, factual platform behavior,
  error-message interpretation, and doc lookups — answer those directly.
