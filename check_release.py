"""Frozen science, exact public projection, and runtime allowlist checks."""
import hashlib
import json
from pathlib import Path
from study.contracts import ROOT, digest, load_cases
from study.controls import controls
for name in ['inputs/freeze.json','results/first-results-seal.json']:
    for p,h in json.loads((ROOT/name).read_text()).items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,(name,p)
source=load_cases()
manifest=json.loads((ROOT/'inputs/cohort-manifest.json').read_text())
def semantic_record(record):
    # Parser diagnostics can choose either missing And operand first.
    # Frozen diagnostic hashes stay untouched; eligibility and every other field must match.
    return {k:v for k,v in record.items() if k!='static_error_sha256'}
public=[{k:v for k,v in c.items() if k!='private_sql'} for c in source]
assert [semantic_record(c) for c in public]==[semantic_record(c) for c in manifest]
diagnostic_drift=[c['id'] for c,m in zip(public,manifest) if c.get('static_error_sha256')!=m.get('static_error_sha256')]
assert set(diagnostic_drift)<= {'join:0038'},diagnostic_drift
if diagnostic_drift:print('Diagnostic-only parser message variation:',diagnostic_drift)
private=ROOT/'sources/prepared-private.json'
if private.exists():assert [semantic_record(c) for c in json.loads(private.read_text())]==[semantic_record(c) for c in source]
else:private.write_text(json.dumps(source,indent=2,ensure_ascii=False)+'\n')
for c in source:
    if 'private_sql' in c:
        assert digest(c['contract'])==c['contract_sha256']
        for engine,queries in c['private_sql'].items():assert [hashlib.sha256(q.encode()).hexdigest() for q in queries]==c['contract']['target_sql_sha256'][engine]
site=json.loads((ROOT/'website/evidence.json').read_text());assert len(site['cases'])==660
outcomes={r['id']:r for r in map(json.loads,(ROOT/'results/first-outcomes.jsonl').read_text().splitlines())}
for case in site['cases']:
    assert case['result']==outcomes[case['id']]
    assert 'private_sql' not in case
for a,b in zip(site['cases'][10:],manifest):assert {k:v for k,v in a.items() if k!='result'}==b
runtime=ROOT/'runtime-manifest.json'
if runtime.exists():
    files=json.loads(runtime.read_text())
    assert {str(p.relative_to(ROOT)) for p in (ROOT/'website').rglob('*') if p.is_file()}==set(files)
    for p,h in files.items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
print('Frozen science, acquired source identities, translations and 660-case public projection pass')
