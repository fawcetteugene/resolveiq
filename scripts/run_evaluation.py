import json
from pathlib import Path
from app.agent import run_agent
from app.evaluation import run_evaluation, export_report, maybe_future_agi_eval
cases=json.loads(Path('data/scenarios.json').read_text())
improved=run_evaluation(cases,run_agent)
baseline=run_evaluation(cases,run_agent,baseline=True)
report={'improved':improved,'baseline':baseline,'future_agi':maybe_future_agi_eval('Grounded response with source KB-001','KB-001')}
print(json.dumps(report,indent=2)); print('Artifacts:',export_report(report))
