# Test plan

Backend unit tests cover missing payment evidence, prompt injection, grounded configuration resolution, defect ticket creation, health, schema validation and malformed short input. Frontend has a smoke test and CI build. The Reliability Lab uses 20 synthetic cases split conceptually as development and held-out evaluation cases in `data/scenarios.json`. Docker build and browser journeys should run in CI or a local environment with Docker and Playwright installed.
