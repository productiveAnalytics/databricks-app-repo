---
name: building-enterprise-applications-with-databricks-apps
description: >-
  Course-specific grounding for the Databricks instructor-led course "Building
  Enterprise Applications with Databricks Apps" (3 modules: Building Intelligent
  Applications, Advanced Patterns, Production Readiness). Use this skill when a
  learner, instructor, or TA asks about anything taught in this course —
  Databricks Apps anatomy and supported frameworks, AppKit and `databricks apps
  init` templates, the `app.yaml` manifest, app vs. on-behalf-of (OBO) user
  authorization and the dual-identity model, Unity Catalog-governed data access
  from an app, SQL warehouse / model serving / Lakebase / jobs app resources,
  external API integration, secrets management (workspace secret scopes vs. UC
  secrets), structured logging, OpenTelemetry telemetry, error handling and
  retries, least-privilege grants, app access control, and scaling or
  troubleshooting a deployed app. Read `course_pack.md` for the concept map,
  teaching order, notebook list and scope; `links.md` for the vetted public
  Databricks documentation paths (cloud-prefix aware for AWS, Azure and GCP);
  `faq.md` for vetted product answers plus draft instructor- and
  course-derived Q&A including course facts (catalogs, schemas, tables,
  compute); `misconceptions.md` for false premises to correct;
  `best_practices.md` for the practices this course teaches and why. Pair with
  the reusable `course-teaching-assistant` skill, which supplies the TA
  behaviors and guardrails.
---

# Building Enterprise Applications with Databricks Apps — course grounding pack

This skill is the **course-specific knowledge layer** for the instructor-led
course *Building Enterprise Applications with Databricks Apps*. It contains no
behavior of its own: the reusable `course-teaching-assistant` skill defines how
the Teaching Assistant behaves (navigator, best-practice, troubleshoot-by-hint-ladder,
no-solution-write, feature-availability, misconception-correction, platform-FAQ,
and the resource-linking and sourcing guardrails), while the files here supply
*what is true for this course*. When a question touches this course, load
`course_pack.md` first to locate the topic in the teaching order (Module 01
Building Intelligent Applications → 02 Advanced Patterns → 03 Production
Readiness) and to respect scope; use `links.md` to cite only public Databricks
documentation, selecting the correct cloud prefix (AWS, Azure, or GCP) and
appending the stored path; use `faq.md` for answers — treating Section 1 as
vetted, Sections 2 and 3 as **DRAFT pending instructor review**, and keeping
graded-lab content sealed (hints only, never a pasted solution); and use
`misconceptions.md` and `best_practices.md` to correct false premises and explain
the *why* behind a recommended pattern. Cite public Databricks sources only —
never internal material, provenance tags, decks, or third-party/competitor
sources — and when a learner is debugging, give one hint at a time rather than a
corrected implementation.
