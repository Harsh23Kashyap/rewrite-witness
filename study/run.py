"""One frozen first run; refuses to overwrite outcomes."""
import collections
import json
import platform
import sqlite3
import time
from pathlib import Path
import duckdb
from study.contracts import ROOT
from study.controls import controls
from study.witness import METHODS, search

if __name__ == '__main__':
    out = ROOT / 'results'
    out.mkdir(exist_ok=True)
    path = out / 'first-outcomes.jsonl'
    started = time.time()
    cases = json.loads((ROOT / 'sources/prepared-private.json').read_text())
    with path.open('x') as handle:
        for case in controls() + cases:
            if case.get('static_state') == 'outside_prepared_scope':
                record = {'id':case['id'], 'state':'outside_prepared_scope', 'reason':case['static_reason']}
            else:
                record = {'id':case['id'], 'methods':{method:search(case, method) for method in METHODS}}
                if case['id'].startswith('control:'):
                    record['expected_witness'] = case['expected_witness']
                    if not case['expected_witness'] and any(r['state'] == 'witness' for r in record['methods'].values()):
                        handle.write(json.dumps(record) + '\n');handle.flush()
                        raise RuntimeError('equivalent_control_false_witness')
            handle.write(json.dumps(record, ensure_ascii=False) + '\n');handle.flush()
            print(case['id'], flush=True)
    (out / 'runtime.json').write_text(json.dumps({'elapsed_seconds':time.time()-started, 'python':platform.python_version(), 'sqlite':sqlite3.sqlite_version, 'duckdb':duckdb.__version__, 'completed_records':len(cases)+10}, indent=2)+'\n')
