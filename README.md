# NetSage AI

NetSage AI is an MVP for AI-assisted Cisco lab troubleshooting with deterministic checks, evidence validation, and mandatory human review. It is advisory only: it never connects to devices, executes Cisco commands, or applies a fix.

## Problem Statement

Junior engineers must connect symptoms, topology notes, and Cisco show output without treating an LLM as ground truth. NetSage AI makes this process visible and reviewable.

## Architecture

Case input → rule checker → Groq or mock diagnosis → evidence validation → human accept/edit/reject → JSON records → dashboard.

The Streamlit NOC-style UI calls a compact FastAPI backend. CSV stores the case dataset and JSON stores reviews, responsible-AI corrections, and evaluation results.

## Features

- 30 internally consistent lab scenarios covering VLANs, DHCP, DNS, static/dynamic routing, ACLs, NAT, wireless, trunks, and interfaces.
- Deterministic duplicate-IP, subnet-mask, gateway, interface-down, missing-VLAN, and missing-route checks.
- Offline mock mode plus configurable real Groq mode using only the official groq SDK.
- Pydantic JSON validation, evidence checking, retry-on-invalid JSON, and mandatory human review.
- Accept, edit (preserving original), and reject (requiring a comment) workflows.
- Streamlit/Plotly dashboard and five documented AI-correction examples.

## Tech Stack and Groq

Python 3.11+, FastAPI, Pydantic, Uvicorn, Streamlit, Pandas, Plotly, pytest, python-dotenv, and Groq. No OpenAI package or API is used. Groq is the sole real AI provider; its key and model are environment variables. Set GROQ_MODEL to a currently available Groq model suitable for structured JSON generation.

## Installation

Create and activate a virtual environment, then run `pip install -r requirements.txt` and copy `.env.example` to `.env`.

For offline demo: set `AI_MODE=mock`. No key or internet is needed.

For real diagnosis: set `AI_MODE=real`, `GROQ_API_KEY=your_groq_key`, and `GROQ_MODEL=your_available_model`.

Start the backend with `python -m uvicorn app.main:app --reload --port 8000`.

Start the UI with `streamlit run dashboard/streamlit_app.py`.

## Dataset, Evaluation, and Tests

The project ships with 30 cases in `data/cases.csv`; regenerate with `python scripts/seed_cases.py`. Run the primary checker demo with `python scripts/run_rule_checker.py`, project evaluation with `python scripts/evaluate_cases.py`, and tests with `pytest -q`.

Evaluation labels root-cause matching as approximate agreement because it uses transparent normalized keyword overlap, not a scientific ML benchmark.

## Demo

Open Case Explorer, select CASE-001, inspect supplied evidence, run diagnosis, and point out the advisory warning. Then save an Accept/Edit/Reject review. Dashboard metrics update from stored review JSON. The Responsible AI page documents five human corrections. CASE-001 deliberately requests route, ACL, and trunk investigation instead of asserting a missing route.

## Problem Statement Compliance

| Requirement | Implementation | File |
|---|---|---|
| 30+ cases | Seeded 30-case CSV | `data/cases.csv` |
| Prompt library | Strict JSON prompt and examples | `app/prompts/` |
| Rule checker | Deterministic Python checks | `app/services/rule_checker.py` |
| Evidence validation | Reference validation | `app/services/evidence_validator.py` |
| Groq AI | Configurable SDK client | `app/services/groq_client.py` |
| Human review | Accept/edit/reject workflow | `app/services/review_service.py` |
| Dashboard | Streamlit and Plotly | `dashboard/streamlit_app.py` |
| Responsible AI | Five correction records | `data/responsible_ai_log.json` |
| Evaluation | Metrics and results persistence | `scripts/evaluate_cases.py` |
| Tests | Checker, schema, evidence, API tests | `tests/` |

## Limitations

This project parses concise lab evidence rather than full device configurations, uses JSON instead of a database, and presents remediation only as human-approved instructions. Future work can strengthen parsing and review analytics.
