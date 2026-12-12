"""Registered paired descriptive summary; never treats released labels as truth."""
import collections
import json
import numpy as np
from study.contracts import ROOT
from study.witness import METHODS

if __name__=='__main__':
    records=[json.loads(x) for x in (ROOT/'results/first-outcomes.jsonl').read_text().splitlines()]
    assert len(records)==660
    controls=[r for r in records if r['id'].startswith('control:')]
    source=[r for r in records if not r['id'].startswith('control:')]
    prepared=[r for r in source if 'methods' in r]
    assert len(source)==650 and len(prepared)==276
    yields={m:sum(r['methods'][m]['state']=='witness' for r in prepared) for m in METHODS}
    differences=np.array([int(r['methods']['boundary']['state']=='witness')-int(r['methods']['predicate']['state']=='witness') for r in prepared])
    rng=np.random.default_rng(20261212)
    bootstrap=np.array([rng.choice(differences,size=len(differences),replace=True).mean() for _ in range(10000)])
    counts={m:dict(sum((collections.Counter(r['methods'][m]['counts']) for r in prepared),collections.Counter())) for m in METHODS}
    output={'total_source_pairs':650,'prepared_pairs':276,'unsupported_pairs':374,'witness_counts':yields,'primary_boundary_minus_predicate_fraction':float(differences.mean()),'exploratory_row_bootstrap_95':np.quantile(bootstrap,[.025,.975]).tolist(),'fixes':int((differences==1).sum()),'losses':int((differences==-1).sum()),'instance_outcomes':counts,'control_witnesses':{r['id']:{m:r['methods'][m]['state'] for m in METHODS} for r in controls},'workloads':{w:{m:sum(r['id'].startswith(w+':') and r['methods'][m]['state']=='witness' for r in prepared) for m in METHODS} for w in ['join','sdss','sqlshare']},'limits':['Authored translated superset schemas, not the missing original schemas.','Finite search cannot establish equivalence.','Paired row bootstrap is exploratory because related query templates are dependent.','Published source labels are not ground truth for these contracts.']}
    (ROOT/'results/summary.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(output,indent=2))
