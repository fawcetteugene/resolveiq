# ResolveIQ

Reliable AI customer support and intelligent defect triage for the Future AGI Hacks customer support and experience track.

ResolveIQ turns vague customer complaints into grounded next steps. It searches a fictional knowledge base, asks for missing evidence, separates safe guidance from human-only actions, and produces a structured escalation draft when the evidence is not enough.

## What is built

- FastAPI backend with Pydantic validation and a local searchable knowledge base.
- React, TypeScript, Vite and responsive CSS dashboard.
- Controlled agent workflow with privacy checks, classification, retrieval, evidence gating, resolution, clarification and escalation.
- Draft ticket schema with evidence gaps and acceptance criteria.
- Reliability Lab with 20 synthetic scenarios, baseline versus grounded agent comparison, JSON/CSV export, and local Future AGI Agent Learning Kit check when installed.
- Docker, Compose, Makefile and GitHub Actions.

This demo uses fictional organizations, records and business rules. It does not change live customer systems.

## Quick start

```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd frontend && npm install && npm run build && cd ..
PYTHONPATH=backend uvicorn app.main:app --reload --port 8000
```

Open `http://localhost:5173` after `cd frontend && npm run dev`, or use the API at `http://localhost:8000`.

## Demo

1. Open AI workspace and submit: `The checkout tax region is blank in Settings.` See a KB citation and safe admin guidance.
2. Submit: `My payment failed.` See the missing evidence questions.
3. Submit: `The app crashes after I click Pay, every time. Expected a confirmation page.` See a draft escalation with explicit unknowns.
4. Open Reliability Lab and run the held-out evaluation. The report is local and deterministic unless hosted Future AGI credentials are configured.

## Future AGI integration

The project follows the current docs path: `agent-learning-kit==0.3.8` and `fi.alk.evals`. The local adapter calls a local `contains` metric with no credentials. Hosted evaluation is intentionally opt-in because hosted Turing evaluations consume account credits. Set `FI_API_KEY` and `FI_SECRET_KEY` in `.env` only after creating them in Future AGI. The app reports hosted status rather than inventing results. Tracing can be enabled in the Future AGI environment according to the official trace setup.

## Verification status

The repository contains automated backend tests, a frontend smoke test, CI configuration, Docker configuration, requirements and docs. Actual test and evaluation output should be regenerated with `make test`, `make build`, `make eval`, and `docker compose build` in the target environment. No hosted URL, video URL or cloud evaluation result is claimed unless verified.

## Architecture

```mermaid
flowchart LR
  UI[React dashboard] --> API[FastAPI]
  API --> Agent[Controlled support workflow]
  Agent --> KB[(Synthetic knowledge base)]
  Agent --> Eval[Future AGI local SDK / optional hosted eval]
  Agent --> Review[Human approval]
  Review --> Ticket[Draft ticket]
```

## License

MIT. Built by Techies Kenya.

