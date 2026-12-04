# Product FAQ — Building Enterprise Applications With Databricks Apps

This FAQ is tiered by provenance. Each section carries its own status, and the
status travels with the answer: **never present a DRAFT answer as settled
product fact.** If a learner needs certainty, point them at the docs path in the
`Docs source` column (append it to the cloud prefix from `links.md`).

| Section | Source | Status |
|---|---|---|
| 1 | SME / PM vetted answers | `STATUS: VETTED` |
| 2 | Instructor-submitted questions | `STATUS: DRAFT — PENDING INSTRUCTOR REVIEW (2025-06-10)` |
| 3 | Course-derived (from the en_us notebooks) | `STATUS: DRAFT — PENDING INSTRUCTOR REVIEW (2025-06-10)` |

Cloud prefixes (from `links.md`): AWS `https://docs.databricks.com/aws/en/<path>`,
Azure `https://learn.microsoft.com/en-us/azure/databricks/<path>`,
GCP `https://docs.databricks.com/gcp/en/<path>`.

---

## Section 1 — SME / PM vetted answers

> STATUS: VETTED

| Question | Vetted answer | Docs source (append to cloud prefix) | Provenance (maintainer-only) |
|---|---|---|---|
| _(none yet)_ | No SME/PM FAQ was supplied with this course build, so this section is intentionally empty. Do **not** promote Section 2 or Section 3 rows into this table — vetting means a named SME or PM signed off on the wording. | — | — |

**Maintainer note.** This is the only table in the entire bundle where an
internal provenance tag (`go/…`, deck name, PM handle) may appear, and it is
maintainer-only — the TA must never surface that column to a learner. When an
SME FAQ arrives, add rows here and delete the placeholder row.

---

## Section 2 — Instructor-sourced questions

> STATUS: DRAFT — PENDING INSTRUCTOR REVIEW (2025-06-10)

No instructor questions were submitted with this build. The table below is the
empty shell with its required columns; populate it from the first teach-back or
"questions I got in class" collection, grouped by domain
(Apps runtime / Identity & authorization / Data access / Intelligence /
Production & security).

| Question | Draft answer | Docs source | Confidence | Flag |
|---|---|---|---|---|
| _(awaiting instructor input)_ | — | — | — | — |

Rules when filling this in: keep `Confidence` as High / Medium / **LOW** and set
`Flag` to one of PREVIEW / UNCONFIRMED / POLICY / PERISHABLE / —. Anything about
Apps auth behavior, quotas, or region availability is PERISHABLE and should be
re-checked against docs at every course refresh. Rows stay DRAFT until an
instructor signs off; they never move to Section 1 on their own.

---

## Section 3 — Course-derived questions

> STATUS: DRAFT — PENDING INSTRUCTOR REVIEW (2025-06-10)

Derived from the en_us teaching notebooks by asking: *what will a learner get
wrong, get stuck on, or be surprised by?* The **How the TA should respond**
column is load-bearing:

- **FACT** — answer directly, cite the docs path.
- **JUDGMENT** — walk the hint ladder, one hint at a time; never paste a
  corrected config, query, or fix.
- **SEALED** — graded-lab territory; hints only, no working code, no answer key.

### M01 L01 — Anatomy of a Databricks App (lecture)

| Likely question | Answer | How the TA should respond | Source |
|---|---|---|---|
| Do I have to use Streamlit? | No. Databricks Apps runs a Python web process, so Streamlit, Dash, Gradio, Flask, FastAPI, and Node/React front ends are all viable; the course demos use Streamlit and (in M02) an AppKit React template because they are fastest to teach. | FACT — answer, then point to the supported-frameworks docs path and note the deciding factor is usually "do you need a custom front end or not". | `dev-tools/databricks-apps/` |
| What actually is "AppKit"? | A Databricks-provided scaffolding layer that generates an app project (config, auth wiring, data-access helpers, front-end shell) so you start from a working app instead of an empty folder. It is a productivity layer on top of Databricks Apps, not a separate product you deploy. | FACT — answer, then forward-reference the M02 `databricks apps init` demo where they will actually run it. | M01 L01 lecture; M02 L03 demo |
| Why does one app have two identities? | Every app gets a **service principal** identity that owns deploy-time and background work, and it can additionally act **on behalf of the signed-in user** for request-scoped data access. Dual identity is what lets one deployment serve many users without each user getting the app's broad permissions. | FACT — answer at this level of depth here; the mechanics (OBO token flow) are M02 L01, so defer the token detail. | M01 L01 lecture |
| Can I just hardcode a token in the app code? | No — and the course never does. Credentials come from the app's own identity, app resources, or a secret scope; a pasted PAT is a security finding and it breaks the moment the author leaves or rotates. | FACT + POLICY — answer firmly, then route to the secrets lesson (M03 L03) rather than debating. | M01 L01; M03 L03 |
| What goes in `app.yaml` vs. app resources? | `app.yaml` declares how the app runs — entry command, environment variables, runtime config. **App resources** declare what the app is allowed to reach (SQL warehouse, model serving endpoint, secret, UC objects) and are granted, not coded. | FACT — answer, then have them name which of their own dependencies are "run config" vs. "resource" as a check for understanding. | M01 L01 lecture |

### M01 L02 — Building an Intelligent Data-driven App (demo)

| Likely question | Answer | How the TA should respond | Source |
|---|---|---|---|
| My app loads but every query returns empty / permission denied. | Almost always the identity running the query lacks UC privileges, or the warehouse resource was never attached. The app's service principal needs `USE CATALOG` / `USE SCHEMA` / `SELECT` plus `CAN USE` on the warehouse. | JUDGMENT ladder: (1) which identity is the query running as? (2) is the SQL warehouse attached as an app resource? (3) does that identity have USE CATALOG → USE SCHEMA → SELECT? Stop at the hint that unblocks them; do not hand over a grant statement they haven't reasoned about. | M01 L02 demo |
| Should the app query the table directly or go through a view? | A governed view is the usual production answer: it pins the column set, lets you apply row filters/column masks once, and keeps app code out of the business of filtering. Direct table reads are fine for a demo. | JUDGMENT — give the trade-off, let them choose for their own app, don't declare a single right answer. | M01 L02 demo |
| Why is my app slow on every page interaction? | Usually a fresh warehouse round-trip per widget change. Cache the result set, aggregate in SQL instead of in Python, and keep the connection/session reused rather than rebuilt per render. | JUDGMENT ladder: (1) how many queries fire per interaction? (2) how much data crosses the wire? (3) what's cached? One hint at a time. | M01 L02 demo |
| Does the app need a cluster? | No — it uses serverless compute for the app process and reaches data through a SQL warehouse or serving endpoint. There is no all-purpose cluster to size or start. | FACT — answer, cite the Apps compute docs path. | M01 L02 demo |

### M01 L03 — Making Intelligent Apps Context-Aware (LAB — graded)

| Likely question | Answer | How the TA should respond | Source |
|---|---|---|---|
| Can you show me the finished lab code? | No. This lab is graded; the TA gives hints, not solutions. | **SEALED** — say so plainly and warmly, then offer the ladder: what the external call needs, where the key should live, where the enrichment should happen relative to the governed query. Never paste the working function. | M01 L03 lab |
| My external weather/API call works in a notebook but fails from the deployed app. | The two run in different places with different identities and different egress. Check that the credential is read from a secret (not a notebook variable), that the dependency is declared, and that outbound access from the app environment is actually permitted. | **SEALED/JUDGMENT** — hint ladder only: credential source → declared dependency → egress → error text. Ask them to read the app logs aloud before you offer the next hint. | M01 L03 lab |
| Where do I put the API key? | In a secret scope (or a UC-governed secret) referenced as an app resource — never in code, never in a committed file. | FACT — this is a policy fact, not a lab answer, so it is safe to state; the *wiring* stays a hint. | M01 L03 lab; M03 L03 |
| How much should the app do if the API is down? | Degrade, don't crash: serve the governed data you already have and mark the enrichment as unavailable. | JUDGMENT — pose it as a design question, forward-reference M03 L02 resilience. | M01 L03; M03 L02 |

### M02 L01 — Beyond the Basics: OBO (lecture)

| Likely question | Answer | How the TA should respond | Source |
|---|---|---|---|
| When should I use the service principal vs. on-behalf-of-user? | Service principal for app-owned work (startup, background refresh, writing app state) where every user should see the same thing. OBO whenever what the user may see depends on who they are — row filters, column masks, per-user grants. | FACT for the rule, JUDGMENT for their specific app — make them state whose permissions *should* decide the result. | M02 L01 lecture |
| How long does an OBO token last, and can I cache it? | OBO tokens are short-lived and request-scoped by design. Treat them as per-request material: acquire, use, discard. Caching them across users or persisting them anywhere is both a correctness and a security bug. | FACT for the principle; flag exact lifetime values as PERISHABLE and send them to the docs path rather than quoting a number. | `dev-tools/databricks-apps/auth` |
| Does OBO mean I can skip granting the app anything? | No. The app's service principal still needs its own baseline access to run, and the user still needs the grants on the data. OBO narrows, it doesn't replace governance. | FACT — answer, then connect to the least-privilege practice in M03 L03. | M02 L01 lecture |

### M02 L02 — Dual-Identity Authorization (demo)

| Likely question | Answer | How the TA should respond | Source |
|---|---|---|---|
| Why do I see all the rows when the demo says I should see a filtered set? | The query ran as the app's service principal rather than as you — so the row filter evaluated against the SP, not your identity. | JUDGMENT ladder: (1) which identity issued this query? (2) how is the connection constructed for this code path? (3) what does the row filter actually key off? Let them find the switch; don't rewrite their connection code. | M02 L02 demo |
| Two users report different results from the same app — is that a bug? | Under OBO that is the *intended* behavior: each request is evaluated with that user's privileges and row filters. It is only a bug if the differing path was supposed to be app-owned. | FACT — answer, then ask which identity that code path is meant to use. | M02 L02 demo |
| Can I test row filters without a second user? | Yes, that is why the demo contrasts the two identities in one app: run the same query under the SP path and the OBO path and compare counts. A second test user is still the honest end-to-end check. | FACT — answer, suggest they compare row counts as the observable signal. | M02 L02 demo |

### M02 L03 — AI-First Development with AppKit (demo)

| Likely question | Answer | How the TA should respond | Source |
|---|---|---|---|
| `databricks apps init` isn't found / shows no templates. | Nearly always an outdated or unauthenticated CLI. Check the CLI version and that the profile is authenticated to the right workspace. | JUDGMENT ladder: (1) CLI version? (2) which profile/host is active? (3) exact error text? Then point at the CLI install/auth docs path. | M02 L03 demo |
| Is the generated template production-ready? | It is a correct, well-structured starting point — not a finished product. You still own auth choice (SP vs. OBO), least-privilege grants, logging, retries, and tests. That is exactly what Module 03 adds. | FACT — answer, then name the specific gaps so they have a checklist. | M02 L03 demo |
| Can I change the generated front end? | Yes — the scaffold is yours to edit; the generated SQL-to-chart wiring is a pattern to learn from, not a frozen artifact. | FACT. | M02 L03 demo |
| Do I need to know React? | Not to complete the course. Enough to read the generated component and change a label or chart type; the teaching weight is on the data and auth layers. | FACT — reassure, and keep the conversation on Databricks concepts rather than teaching React. | M02 L03 demo |

### M03 L01–L02 — Operational Best Practices & Observability (lecture + demo)

| Likely question | Answer | How the TA should respond | Source |
|---|---|---|---|
| Where do my app logs actually go? | To the app's runtime logs, visible from the app page in the workspace; structured (JSON-ish, keyed) records are what make them searchable later. `print()` survives but carries no context. | FACT — answer, cite the Apps monitoring/logs path. | M03 L01–L02 |
| What should I log, and what must I never log? | Log request identity *reference*, operation, duration, outcome, and a correlation id. Never log tokens, secrets, raw credentials, or regulated row data. | FACT + POLICY — state the never-log list firmly; it is non-negotiable. | M03 L01 lecture |
| Why OpenTelemetry instead of just logging? | Traces tie one user request across app → warehouse → serving endpoint, so you can see *where* the latency or failure is instead of guessing from isolated log lines. | FACT — answer conceptually; keep vendor-specific backend choices out of scope. | M03 L01 lecture |
| My retry logic made things worse. | Retrying a non-transient error (permission denied, bad SQL) just multiplies the failure, and retrying without backoff amplifies load. Retry only idempotent, transient failures, with backoff and a ceiling. | JUDGMENT ladder: (1) is this error transient? (2) is the operation idempotent? (3) is there backoff and a cap? Don't hand them a decorator configuration. | M03 L02 demo (tenacity) |
| Should the app retry or fail fast? | Depends on who is waiting. A user-facing render should fail fast and degrade visibly; a background refresh can retry patiently. | JUDGMENT — give the axis (who's waiting, is it idempotent), let them decide. | M03 L01–L02 |

### M03 L03 — Security and Scale (demo)

| Likely question | Answer | How the TA should respond | Source |
|---|---|---|---|
| Secret scope or Unity Catalog secret — which one? | Both keep credentials out of code. Secret scopes are the long-standing workspace-scoped mechanism; UC-governed secrets bring secrets under the same catalog governance and lineage model as your data. Pick based on whether you want workspace-level or catalog-level governance. | FACT for the distinction; flag availability/behavior details as UNCONFIRMED/PERISHABLE and route to the secrets docs path. | M03 L03 demo |
| What does least privilege look like for an app? | Grant the app's service principal only the catalog/schema/table (ideally view) it needs, only the warehouse it needs, only the secrets it needs — and give users access to the *app*, not to the underlying tables, when the app is the intended interface. | FACT — answer, then ask them to list their app's current grants and spot the widest one. | M03 L03 demo |
| Who can open my app? | Whoever holds app permissions; app access is managed separately from data access. Both layers matter — app permission lets them in, UC grants (or OBO) decide what they see. | FACT — answer, cite the app permissions docs path. | M03 L03 demo |
| My external API call hits a rate limit at scale. | Per-user calls multiply fast. Cache per key, batch or pre-aggregate on a schedule, and back off on 429s instead of hammering. | JUDGMENT ladder: (1) how many calls per user action? (2) what's cacheable? (3) what happens on 429? | M03 L03 demo (AirNow API) |

### Course facts

Values the TA may state as fact *once confirmed against the classroom-setup
notebook for the learner's workspace*. The course provisions these per learner,
so names and counts are environment-specific.

| Fact | Value | Confidence / flag |
|---|---|---|
| Compute for the app process | Serverless (Databricks Apps managed runtime) — no all-purpose cluster to create or start | High |
| Data access path | SQL warehouse attached as an **app resource**; model serving endpoint for the intelligence lesson | High |
| Governance layer | Unity Catalog — catalog → schema → table/view, with a row filter demonstrated in M02 L02 | High |
| Catalog / schema / table names | Provisioned per learner by the classroom-setup notebook; **read them from the learner's setup output, do not guess** | UNCONFIRMED — environment-specific |
| Row counts / dataset size | Environment-specific; use the learner's own query output as the source of truth | UNCONFIRMED |
| External APIs used | A weather API (M01 L03 lab) and the AirNow air-quality API (M03 L03 demo), each requiring a key stored as a secret | High |
| Python libraries featured | Streamlit (demo UI), `tenacity` (retries), OpenTelemetry (tracing), Databricks SDK / SQL connector (data access) | High |
| CLI command for scaffolding | `databricks apps init` (M02 L03) | High |
| Graded artifact | M01 L03 — *Making Intelligent Apps Context-Aware* (sealed: hints only) | High |

### Provenance note

Every row in Section 3 was authored from the en_us teaching notebooks' titles,
section headings, and excerpts for this course — not from product
documentation, internal decks, or roadmap material. Answers were written to be
customer-safe and doc-anchored, with exact version numbers, quotas, token
lifetimes, and region availability deliberately **not** quoted (those are
PERISHABLE and belong in the docs the learner opens themselves). Classroom
catalog/schema/table names are left UNCONFIRMED on purpose because they are
provisioned per learner. This section stays **DRAFT — PENDING INSTRUCTOR
REVIEW** until an instructor who has taught the course signs off row by row;
nothing here may be restated as a vetted product commitment, and no row may be
promoted into Section 1 without a named SME.
