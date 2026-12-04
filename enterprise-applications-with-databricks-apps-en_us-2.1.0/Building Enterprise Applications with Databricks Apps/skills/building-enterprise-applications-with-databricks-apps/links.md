# Course Links — Building Enterprise Applications With Databricks Apps

> STATUS: VETTED (extracted from the en_us notebooks and link-checked on <DATE>)

## How to use this file

Every entry in Sections A and B stores a **documentation path**, not a full URL.
Append the path to the cloud prefix for the learner's workspace:

| Cloud | Prefix |
|---|---|
| AWS (course default) | `https://docs.databricks.com/aws/en/<path>` |
| Azure | `https://learn.microsoft.com/en-us/azure/databricks/<path>` |
| GCP | `https://docs.databricks.com/gcp/en/<path>` |

Example: path `dev-tools/databricks-apps/` on AWS →
`https://docs.databricks.com/aws/en/dev-tools/databricks-apps/`

Section C entries are marketing/blog/training URLs that live outside the docs
tree, so they are stored as full URLs by exception.

---

## Section A — Links in the course notebooks

### A1. Databricks Apps core (Module 01 — Building Intelligent Applications)

| Topic | Path | Taught in |
|---|---|---|
| Databricks Apps overview | `dev-tools/databricks-apps/` | M01 Lecture — Anatomy of a Databricks App |
| Get started with Databricks Apps | `dev-tools/databricks-apps/get-started` | M01 Lecture; M01 Demo |
| Develop a Databricks app (supported frameworks, local dev) | `dev-tools/databricks-apps/app-development` | M01 Lecture — Anatomy of a Databricks App |
| App configuration (`app.yaml`, env vars, command) | `dev-tools/databricks-apps/configuration` | M01 Lecture; M01 Demo |
| App resources (SQL warehouse, secret, serving endpoint, UC objects) | `dev-tools/databricks-apps/resources` | M01 Lecture; M01 Demo; M03 Demo — Security and Scale |
| Databricks CLI (install + authenticate) | `dev-tools/cli/` | M01 Demo; M02 Demo — AI-First Development with AppKit |
| Databricks CLI command reference (`databricks apps …`) | `dev-tools/cli/commands` | M02 Demo — AI-First Development with AppKit |

### A2. Identity and authorization (Module 01 Lecture, Module 02)

| Topic | Path | Taught in |
|---|---|---|
| Databricks Apps authorization (app SP vs. on-behalf-of-user) | `dev-tools/databricks-apps/auth` | M01 Lecture; M02 Lecture — Beyond the Basics; M02 Demo — Dual-Identity Authorization |
| Service principals | `admin/users-groups/service-principals` | M01 Lecture; M02 Demo |
| OAuth machine-to-machine (M2M) authentication | `dev-tools/auth/oauth-m2m` | M02 Lecture — Beyond the Basics |
| OAuth user-to-machine (U2M) authentication | `dev-tools/auth/oauth-u2m` | M02 Lecture — OBO token flow |
| Personal access tokens (contrast with OAuth/OBO) | `dev-tools/auth/pat` | M02 Lecture — Beyond the Basics |
| Unity Catalog privileges and securable objects | `data-governance/unity-catalog/manage-privileges/` | M02 Demo — Dual-Identity Authorization; M03 Demo — Security and Scale |
| Row filters and column masks | `tables/row-and-column-filters` | M02 Demo — Dual-Identity Authorization |

### A3. Data access and app backends (Modules 01–02)

| Topic | Path | Taught in |
|---|---|---|
| Unity Catalog overview (governed app data) | `data-governance/unity-catalog/` | M01 Demo — Building an Intelligent Data-driven App |
| SQL warehouses (app compute for queries) | `compute/sql-warehouse/` | M01 Demo; M02 Demo — AI-First Development with AppKit |
| Databricks SQL Connector for Python | `dev-tools/python-sql-connector` | M01 Demo; M02 Demo |
| Databricks SDK for Python | `dev-tools/sdk-python` | M01 Lecture; M01 Demo; M03 Demos |
| Serverless compute | `compute/serverless/` | M01 Lecture — where apps run |

### A4. Intelligence in the app (Module 01 Demo/Lab, Module 02 Demo)

| Topic | Path | Taught in |
|---|---|---|
| Mosaic AI Model Serving | `machine-learning/model-serving/` | M01 Demo — Building an Intelligent Data-driven App |
| Foundation Model APIs | `machine-learning/foundation-model-apis/` | M01 Demo; M01 Lab — Making Intelligent Apps Context-Aware |
| Mosaic AI Agent Framework (GenAI app patterns) | `generative-ai/agent-framework/build-genai-apps` | M01 Lecture — intelligent app patterns |
| AI Functions in SQL (`ai_query`) | `large-language-models/ai-functions` | M01 Demo; M02 Demo — AI-First Development with AppKit |

### A5. Production readiness — observability, secrets, scale (Module 03)

| Topic | Path | Infra taught in |
|---|---|---|
| Secret management (secret scopes) | `security/secrets/` | M03 Demo — Security and Scale |
| Create and manage secret scopes | `security/secrets/secret-scopes` | M03 Demo — Security and Scale |
| System tables overview (operational telemetry) | `admin/system-tables/` | M03 Lecture — Operational Best Practices |
| Audit log system table | `admin/system-tables/audit-logs` | M03 Lecture; M03 Demo — Security and Scale |
| Manage app permissions and sharing | `dev-tools/databricks-apps/` | M03 Demo — Security and Scale (access control) |
| Databricks Apps best practices | `dev-tools/databricks-apps/best-practices` | M03 Lecture — Operational Best Practices; M03 Demo — Observability and Resilience |

---

## Section B — Adjacent public docs (not linked in the notebooks, safe to offer)

| Topic | Path | Why a learner asks |
|---|---|---|
| Workspace files (packaging app source) | `files/workspace` | "Where does my app code live?" |
| Git folders (Repos) for app source control | `repos/` | CI/CD for app code |
| Databricks Asset Bundles | `dev-tools/bundles/` | Promoting an app dev → prod |
| Service principal OAuth secrets | `admin/users-groups/service-principals` | Rotating app SP credentials |
| Unity Catalog best practices | `data-governance/unity-catalog/best-practices` | Least-privilege grant design |
| SQL warehouse sizing and autoscaling | `compute/sql-warehouse/warehouse-behavior` | App latency / concurrency questions |
| Query history (debugging app queries) | `sql/user/queries/query-history` | "Which query did my app actually run?" |
| AI/BI Genie spaces | `genie/` | "Should this be an app or a Genie space?" |
| Mosaic AI Vector Search | `generative-ai/vector-search` | Retrieval-backed app features |
| Networking / private connectivity for apps | `security/network/` | Calling external APIs (weather, AirNow) from an app |
| Databricks platform limits | `resources/limits` | Concurrency and payload ceilings |
| Lakehouse monitoring | `lakehouse-monitoring/` | Data-quality signals surfaced in an app |

---

## Section C — Blogs, product pages, and training (full URLs by exception)

| Resource | URL | Use |
|---|---|---|
| Databricks Apps product page | https://www.databricks.com/product/databricks-apps | Positioning / "what is it for" |
| Databricks blog — Databricks Apps | https://www.databricks.com/blog/category/platform | Announcements, GA/preview context |
| Databricks Training & Certification catalog | https://www.databricks.com/training/catalog | Self-paced follow-on courses |
| Databricks Academy (customer) | https://customer-academy.databricks.com/ | Where learners resume this course |
| Databricks App templates (public GitHub) | https://github.com/databricks/app-templates | Starter templates referenced in M02 `databricks apps init` demo |

---

## Link guardrails

- **Public Databricks sources only.** Never share internal resources with a
  learner: internal shortlinks (the company-internal redirect domain), slide
  decks, Confluence pages, roadmap docs, or internal dashboards. Provenance tags
  for those sources belong only in the maintainer-only column of `faq.md`
  Section 1 and are never shown to a learner.
- **No competitor or third-party sources.** Do not cite Snowflake, AWS/GCP/Azure
  marketing, Stack Overflow, Medium, or vendor blogs as authority. Python/React
  framework docs may be *named* (e.g., "see the Streamlit docs") but the TA should
  anchor the answer in Databricks docs.
- **Never invent a URL.** If a path is not in this file, say what the topic is
  called and point to the nearest listed path, or say "I don't have a verified
  link for that."
- **Always match the learner's cloud.** Default to the AWS prefix for this
  delivery; switch prefixes if the learner says Azure or GCP.
- **Paths only in Sections A/B.** Build the URL by concatenating prefix + path;
  do not paste a stored path as if it were a link.
- **Doc-version drift:** if a path 404s during class, fall back to the section
  index (e.g., `dev-tools/databricks-apps/`) rather than guessing a new path.

## Maintenance note

Extracted from the `en_us` notebooks of *Building Enterprise Applications With
Databricks Apps* (3 modules, 10 notebooks) and link-checked on <DATE>. Databricks
Apps is a fast-moving surface: re-verify Section A2 (authorization/OBO) and
Section A5 (app permissions, system tables) each course refresh, and re-check
Section C blog/template URLs, which move most often. Any newly added link must be
a public Databricks domain (`docs.databricks.com`, `learn.microsoft.com`,
`www.databricks.com`, `community.databricks.com`, `github.com/databricks`).
