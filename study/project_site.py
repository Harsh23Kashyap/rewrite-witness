"""Public projection: excludes acquired upstream SQL and historic model outputs."""
import json
from study.contracts import ROOT
from study.controls import CONTROL_SQL, controls

cases=json.loads((ROOT/'inputs/cohort-manifest.json').read_text())
control_cases=controls()
for case,(_,a,b,expected) in zip(control_cases,CONTROL_SQL):
    case.pop('private_sql')
    case.update(authored_sql=[a,b],static_state='authored_control',expected_witness=expected)
records=[json.loads(line) for line in (ROOT/'results/first-outcomes.jsonl').read_text().splitlines()]
byid={r['id']:r for r in records}
for case in control_cases+cases:case['result']=byid[case['id']]
result={'summary':json.loads((ROOT/'results/summary.json').read_text()),'cases':control_cases+cases,'scope':'Saved finite search on authored translated superset schemas. A witness refutes equivalence only under this explicit contract and numeric normalization. No witness is unresolved. Original source schemas are unavailable.','source':{'paper':'https://openproceedings.org/2025/conf/edbt/paper-211.pdf','repository':'https://github.com/AnanyaRahaman/LLMs_SQL_Understanding/tree/f695ca2546a7517a0146e06d060adb50307b6cd6','commit':'f695ca2546a7517a0146e06d060adb50307b6cd6'}}
(ROOT/'website/evidence.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
print(len(result['cases']))
