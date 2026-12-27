install:
	python3 -m venv .venv && . .venv/bin/activate && pip install -r backend/requirements.txt
	cd frontend && npm install
test:
	PYTHONPATH=backend pytest -q backend/tests
	cd frontend && npm test
eval:
	PYTHONPATH=backend python scripts/run_evaluation.py
dev:
	PYTHONPATH=backend uvicorn app.main:app --reload --port 8000
build:
	cd frontend && npm run build
