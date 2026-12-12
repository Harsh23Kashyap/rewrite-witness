"""Separate output reconstruction for saved witness verification."""
import collections
import hashlib
import json
import math
import sqlite3
import duckdb
from study.contracts import ROOT
from study.controls import controls

def canonical(rows):
    tuples = []
    for row in rows:
        cells = []
        for x in row:
            if x is None: cells.append(['null',''])
            elif isinstance(x,(int,float)):
                assert math.isfinite(x)
                cells.append(['number',format(round(float(x),8),'.12g')])
            else:
                assert isinstance(x,str)
                cells.append(['text',x])
        tuples.append(cells)
    return sorted(tuples)

def verify(case, result):
    db = result['database']
    columns = case['contract']['columns']
    assert set(db) == {t['name'] for t in case['contract']['tables']}
    outputs = []
    for engine in ('sqlite','duckdb'):
        connection = sqlite3.connect(':memory:') if engine == 'sqlite' else duckdb.connect(':memory:',config={'threads':1,'enable_external_access':False})
        try:
            for name,rows in db.items():
                assert len(rows)<=2
                assert all(len(row)==len(columns) for row in rows)
                ddl = ','.join('"'+c['name'].replace('"','""')+'" '+c['type'] for c in columns)
                connection.execute('CREATE TABLE "'+name+'" ('+ddl+')')
                if rows: connection.executemany('INSERT INTO "'+name+'" VALUES ('+','.join(['?']*len(columns))+')',rows)
            pair=[]
            for query in case['private_sql'][engine]:
                cursor=connection.execute(query)
                rows=cursor.fetchmany(2001)
                assert len(rows)<=2000
                pair.append({'arity':len(cursor.description),'bag':canonical(rows)})
            assert pair[0]!=pair[1]
            assert pair==result['outputs']
            outputs.append(pair)
        finally:connection.close()
    assert outputs[0]==outputs[1]

if __name__=='__main__':
    frozen=json.loads((ROOT/'inputs/freeze.json').read_text())
    for path,expected in frozen.items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,path
    cases={c['id']:c for c in controls()+json.loads((ROOT/'sources/prepared-private.json').read_text())}
    outcomes=[json.loads(line) for line in (ROOT/'results/first-outcomes.jsonl').read_text().splitlines()]
    assert len(outcomes)==660 and len({r['id'] for r in outcomes})==660
    count=0
    for row in outcomes:
        for method,result in row.get('methods',{}).items():
            assert 1<=result['attempts']<=24
            if result['state']=='witness':verify(cases[row['id']],result);count+=1
    report={'records':len(outcomes),'independently_reexecuted_method_witnesses':count,'freeze_files':len(frozen),'passed':True}
    (ROOT/'results/independent-check.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
