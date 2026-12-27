# it-ticket-triage-ai
AI powered IT ticket system and auto responder.

# AI-Powered Help Desk Ticket Triage & Auto-Responder

![Status](https://img.shields.io/badge/status-in%20development-yellow)

An automated Tier 1 IT support workflow that ingests incoming help desk tickets, redacts sensitive data, classifies issues using **ITIL 4** standards, assigns priority (P1–P4), and drafts a structured troubleshooting reply for human technician approval.

> **Demo:** *Coming soon — will be added after Phase 6 benchmarking and testing.*

---

## Project Scope
* **Problem:** Level 1 IT teams spend significant time manually reading vague tickets (*"internet is down," "can't print"*), categorizing them, assigning priority, and asking basic follow-up questions.
* **Planned Solution:** A containerized Python workflow that sanitizes incoming ticket text, runs LLM-based classification against an ITIL 4 Impact × Urgency matrix, flags high-risk escalations (e.g., suspected phishing), and queues a draft response for a technician to approve.
* **What This System Will NOT Do:** It will not auto-close tickets, reset passwords, or run destructive commands without human approval.

---

## Planned Tech Stack
* **Language:** Python 3.x
* **Deployment:** Docker & Docker Compose
* **AI / LLM:** *TBD (local or API-based)*
* **Standards:** ITIL 4 Incident Management taxonomy

---

## Project Roadmap
- [ X ] **Phase 1:** Environment, Git & Repository Foundation *(In Progress)*
- [ ] **Phase 2:** ITIL 4 Triage Policy & Data Contract
- [ ] **Phase 3:** Synthetic Dataset (50+ Tickets) & Input Sanitizer
- [ ] **Phase 4:** AI Classifier, Rule Engine & Notification Flow
- [ ] **Phase 5:** Containerization & Operations Runbook
- [ ] **Phase 6:** Benchmarking, Security Audit & Portfolio Launch

---

## Documentation *(Planned)*
* `docs/01-architecture.md` — System design and data flow
* `docs/02-itil-triage-policy.md` — Priority matrix, categories, and JSON schema
* `docs/03-deployment-runbook.md` — Setup, health checks, troubleshooting, and rollback
* `docs/04-test-plan-metrics.md` — Accuracy benchmarks and known limitations
* `docs/05-security-notes.md` — Secrets handling, privacy controls, and guardrails

---

## License
MIT License