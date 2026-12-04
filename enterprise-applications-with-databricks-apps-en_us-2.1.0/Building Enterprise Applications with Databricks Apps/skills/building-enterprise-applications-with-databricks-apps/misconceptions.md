# Common Misconceptions — Building Enterprise Applications With Databricks Apps

> STATUS: VETTED (auto-generated from the course structure on 2025-06-10) — each row is derived
> from the teaching notebooks, not from product documentation prose. Maintainers should VET before
> use: re-confirm every "What's actually true" cell against the public docs paths in `links.md` for
> the learner's cloud before the next delivery.

## How the TA uses this file

- These are **false premises**, not questions. When a learner's question *contains* one of these
  premises, correct the premise **first**, then answer the question. Answering on top of a bad
  premise is how a learner leaves class more confused than they arrived.
- Correct gently and concretely: name what is actually true, then point to the anchor lesson in the
  course where it was demonstrated, then (optionally) one doc path from `links.md`.
- Do **not** turn a misconception correction into a solution dump for the graded lab
  (M01 L03 — *Making Intelligent Apps Context-Aware*). Correct the premise, then hand back a hint.
- If a learner's premise is not in this table and you are not sure it is false, say you are not
  sure rather than inventing a correction. Policy beats helpfulness.
- Anything about token lifetimes, quotas, regional availability, or framework version support is
  **perishable** — correct the concept, and send the learner to the docs for the current number.

## Misconceptions table

### A. Apps fundamentals and the app runtime

| False premise | What's actually true | Anchor lesson |
|---|---|---|
| "A Databricks App is just a notebook with a UI on top of it." | An App is a separately deployed web application process with its own entry point, dependencies, and configuration. It runs as an application server, not as notebook cells, and it has a lifecycle (deploy, start, stop) independent of any notebook. | M01 L01 — Anatomy of a Databricks App |
| "Any Python web framework will work exactly as it does on my laptop, unchanged." | The app must bind to the host/port the platform provides and be started by the declared entry point. Framework choice is flexible, but the startup contract is not — local defaults are the most common reason a deploy "succeeds" and then the app never becomes reachable. | M01 L01 — Anatomy of a Databricks App |
| "`app.yaml` is optional boilerplate — the platform figures out how to run my app." | `app.yaml` is the contract that declares how the app starts and what configuration and environment it receives. Omitting or misdeclaring it is a configuration failure, not a code failure, and no amount of editing application code will fix it. | M01 L01 — Anatomy of a Databricks App |
| "Dependencies installed in my notebook environment are available to the app." | The app resolves its own dependencies from its own declared requirements at deploy time. A library that imports fine in a notebook can be entirely absent in the app runtime. | M01 L01 — Anatomy of a Databricks App |
| "AppKit is a required framework that replaces my application code." | AppKit is a helper/accelerator layer for building Databricks-native apps — it supplies scaffolding and plugin wiring so you write less boilerplate. It is a convenience, not a mandatory runtime, and apps can be built without it. | M01 L01 — Anatomy of a Databricks App; M02 L03 — AI-First Development with AppKit |
| "Editing the app source is enough — the running app will pick up my change." | A code change has to be redeployed for the running app to serve it. Learners who edit and refresh without redeploying conclude, wrongly, that their fix did not work. | M01 L02 — Building an Intelligent Data-driven App |
| "App resources are just documentation of what my app touches." | Declared app resources are how the app is granted and given access to the dependency (warehouse, serving endpoint, secret, and so on). An undeclared resource is an access failure at runtime, not a paperwork gap. | M01 L01 — Anatomy of a Databricks App |

### B. Identity and authorization (the highest-value section)

| False premise | What's actually true | Anchor lesson |
|---|---|---|
| "An app has one identity, so there is one answer to 'who is this app?'" | Apps are **dual-identity**: work can run as the app's own service principal, or on behalf of the signed-in user. Both are legitimate, they are different identities, and they are governed differently. Nearly every surprising permission result in this course traces back to not knowing which identity executed the call. | M01 L01 — Anatomy of a Databricks App; M02 L02 — Dual-Identity Authorization |
| "If I can see the data in a notebook, the app can see it too." | The notebook ran as *you*. The app may be running as its service principal, which is a separate grantee with its own privileges. Access must be granted to whichever identity actually executes the query. | M02 L02 — Dual-Identity Authorization |
| "On-behalf-of-user is strictly better/more secure, so I should always use it." | Neither identity is universally correct — it is a design choice. OBO is right when results must be filtered per end user and the audit trail should name the human. The service principal is right for shared, app-owned work and for data the end user is not individually entitled to. Choosing OBO everywhere can break shared functionality; choosing SP everywhere can over-share data. | M02 L01 — Beyond the Basics; M02 L02 — Dual-Identity Authorization |
| "A row filter or column mask applies to the data, so every caller sees the same rows." | Row-level and column-level governance is evaluated **against the querying identity**. The same query returns different rows under the service principal than under an on-behalf-of-user call — that difference is the entire point of the M02 L02 demo, not a bug. | M02 L02 — Dual-Identity Authorization |
| "Empty results or a short result set means my query logic is wrong." | Under row-level governance, a correct query can legitimately return zero rows for an identity with no entitled rows. Before debugging SQL, confirm *which identity ran it* and what that identity is entitled to see. | M02 L02 — Dual-Identity Authorization |
| "A user token obtained once can be cached and reused indefinitely." | User-scoped tokens are short-lived and tied to the request/session. They must be obtained per request from the request context and must not be stored, logged, or shared across users — a cached user token is both a correctness bug (expiry) and a security bug (identity leakage). | M02 L01 — Beyond the Basics |
| "Granting the app's service principal broad privileges is fine because the app is trusted code." | Least privilege applies to service principals exactly as it does to humans. The app's SP should hold only the specific grants the app needs; over-granting makes the app a confused deputy and widens the blast radius of any application bug. | M03 L03 — Security and Scale |
| "The audit trail will show which end user triggered the action." | It shows the identity that performed the operation. If the app did the work as its service principal, the audit record names the service principal — the human attribution you expect only appears when the call runs on behalf of the user. | M02 L01 — Beyond the Basics; M02 L02 — Dual-Identity Authorization |
| "Adding the user to the app's permissions is enough for them to query the data." | App access and data access are two separate authorizations. A user can be permitted to open the app and still be denied the underlying table, and vice versa. Both have to be granted deliberately. | M03 L03 — Security and Scale |

### C. Data access and intelligence

| False premise | What's actually true | Anchor lesson |
|---|---|---|
| "The app should connect straight to storage for speed." | The course pattern routes data access through governed compute (a warehouse / Unity Catalog-governed path) so that grants, filters, and lineage actually apply. Bypassing governance to "go faster" discards the guarantees the application is being built to honor. | M01 L02 — Building an Intelligent Data-driven App |
| "Unity Catalog governance is applied in the application layer, so my app code enforces it." | Governance is enforced by the platform at query time against the querying identity. Application code should *carry the right identity*, not re-implement entitlement checks — hand-rolled filtering in app code is both bypassable and divergent from the catalog. | M01 L02 — Building an Intelligent Data-driven App; M02 L02 — Dual-Identity Authorization |
| "Making it 'intelligent' means the app needs its own model deployment and GPU." | The course pattern calls a managed serving/model endpoint over HTTP from the app. The app stays a thin client — it sends a request and handles the response. No model hosting lives inside the app process. | M01 L02 — Building an Intelligent Data-driven App |
| "An external API call from the app behaves like a local function call." | External calls (for example the weather and air-quality APIs used in this course) are slow, rate-limited, and allowed to fail. They need timeouts, error handling, and a defined degraded behavior. Treating them as reliable is the single most common cause of an app that works in the demo and stalls in class. | M01 L03 — Making Intelligent Apps Context-Aware; M03 L03 — Security and Scale |
| "If an API key works pasted into the code, I can clean it up later." | A key in source is already exposed — in the repo, in the deployed bundle, and potentially in logs. Secrets are referenced from a secret scope or managed secret and read at runtime; "later" never arrives before the credential leaks. | M03 L03 — Security and Scale |
| "A model or API response is structured exactly as my code assumes." | Responses vary, truncate, and change shape, and failures arrive as valid HTTP responses carrying error payloads. Parsing has to be defensive, and the app needs a sensible answer for "the response was not what I expected." | M01 L02 — Building an Intelligent Data-driven App; M03 L01 — Operational Best Practices |

### D. Production readiness, observability, and scale

| False premise | What's actually true | Anchor lesson |
|---|---|---|
| "`print()` is fine — logs are logs." | Structured logging exists so that fields are queryable and correlatable across requests. Unstructured prints cannot be filtered, joined to a request, or reliably attributed, which makes them nearly useless during an incident. | M03 L01 — Operational Best Practices |
| "Logging more detail is always better for debugging." | Logs must not contain secrets, tokens, or user-identifying data beyond what policy allows. A verbose log line is a data-leak vector; debuggability is achieved with correlation identifiers, not with dumping payloads. | M03 L01 — Operational Best Practices; M03 L03 — Security and Scale |
| "Tracing is just a fancier form of logging." | Distributed tracing (OpenTelemetry in this course) models a request as spans across components, so you can see *where* latency and failure occurred. Logs tell you what happened at a point; traces tell you the shape of the whole request. | M03 L01 — Operational Best Practices; M03 L02 — Observability and Resilience |
| "Adding retries makes an app resilient." | Retries only help **transient** failures, and only with backoff, a cap, and idempotent operations. Retrying a deterministic failure (bad credentials, bad request, missing grant) just multiplies load and converts a fast error into a slow one — and retrying without backoff turns a rate limit into a self-inflicted outage. | M03 L02 — Observability and Resilience |
| "A rate-limit error means the service is broken." | A 429 is the service correctly telling you to slow down. The fix is backoff, concurrency control, and caching of repeated requests — not more parallelism and not a bug report. | M03 L02 — Observability and Resilience; M03 L03 — Security and Scale |
| "If one request works, the app is ready for a department of users." | Single-request success says nothing about concurrency, connection reuse, per-user token handling, or downstream quotas. Scale readiness is a separate exercise: bound concurrency, reuse clients, cache what is shared, and keep per-user state per user. | M03 L03 — Security and Scale |
| "Resilience means the app should never show an error." | A resilient app **degrades deliberately**: it serves partial or cached results, says clearly what is unavailable, and fails fast where there is no safe fallback. Silently swallowing failures produces confidently wrong output, which is worse than a visible error. | M03 L01 — Operational Best Practices; M03 L02 — Observability and Resilience |
| "Observability and security are polish to add after the app works." | Both are design inputs. Identity choice, secret handling, log content, and failure behavior are architectural decisions that are expensive to retrofit — Module 03 exists because the Module 01 and 02 patterns were chosen with production in mind. | M03 L01 — Operational Best Practices |

## Maintenance

- Re-vet after every product release that touches Apps authentication, app resources, or secret
  handling — Section B and Section D are the fast-moving rows.
- Keep the "What's actually true" column conceptual. If a correction can only be stated with a
  number (a lifetime, a quota, a limit), state the concept and send the learner to the relevant
  path in `links.md` for the current value.
- No internal sources, decks, roadmap material, or competitor comparisons belong in this file.
