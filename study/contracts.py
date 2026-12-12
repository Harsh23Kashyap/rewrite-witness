"""Source-bound, explicitly translated SQL contracts; never infer real source schemas."""
import csv,hashlib,json,re
from pathlib import Path
import sqlglot
from sqlglot import exp
from sqlglot.errors import ErrorLevel
ROOT=Path(__file__).resolve().parents[1]
SOURCE_COMMIT='f695ca2546a7517a0146e06d060adb50307b6cd6'
FILES={'join':'postgres','sdss':'tsql','sqlshare':'tsql'}
ALLOWED_FUNCTIONS={'And','Or','Exists','Min','Max','Sum','Avg','Count','Abs','Round','Coalesce','Case','If','Cast','TryCast','Upper','Lower','Length','Nullif'}

def digest(value):return hashlib.sha256(json.dumps(value,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def decode_layout(text):
    out=[];quote=None;i=0;changes=0
    while i<len(text):
        ch=text[i]
        if quote:
            out.append(ch)
            if ch==quote:
                if i+1<len(text) and text[i+1]==quote:out.append(text[i+1]);i+=1
                else:quote=None
        elif ch in ["'",'"','[']:
            quote=']' if ch=='[' else ch;out.append(ch)
        elif text.startswith('_x000D_',i):
            out.append('\n');i+=6;changes+=1
        elif ch=='\\' and i+1<len(text) and text[i+1] in ['n','t','r']:
            out.append('\n' if text[i+1]!='t' else ' ');i+=1;changes+=1
        else:out.append(ch)
        i+=1
    return ''.join(out),changes

def table_key(t):return '.'.join(p.name.casefold() for p in t.parts)

def parse_contract(a,b,dialect):
    decoded=[];trees=[];changes=[]
    for sql in [a,b]:
        text,n=decode_layout(sql);decoded.append(text);changes.append(n)
        parsed=sqlglot.parse(text,read=dialect,error_level=ErrorLevel.RAISE)
        if len(parsed)!=1 or not isinstance(parsed[0],(exp.Select,exp.Union,exp.Intersect,exp.Except)):raise ValueError('not_single_read_query')
        t=parsed[0]
        if t.find(exp.Into) or t.find(exp.Window) or t.find(exp.Limit) or t.find(exp.Offset) or t.find(exp.Collate) or t.find(exp.Like) or t.find(exp.ILike):raise ValueError('outside_window_limit_collation_like_scope')
        if any(type(f).__name__ not in ALLOWED_FUNCTIONS for f in t.find_all(exp.Func)):raise ValueError('unsupported_function')
        if any(not isinstance(tab.this,exp.Identifier) for tab in t.find_all(exp.Table)):raise ValueError('nonphysical_table_expression')
        trees.append(t)
    ctes={c.alias.casefold() for t in trees for c in t.find_all(exp.CTE)}
    physical={table_key(tab) for t in trees for tab in t.find_all(exp.Table) if not (len(tab.parts)==1 and tab.name.casefold() in ctes)}
    if not physical or len(physical)>12:raise ValueError('physical_table_count_outside_1_to12')
    names=sorted({c.name.casefold() for t in trees for c in t.find_all(exp.Column) if c.name and c.name!='*'})
    if not names or len(names)>96:raise ValueError('column_count_outside_1_to96')
    text_columns=set();values={name:[] for name in names}
    for t in trees:
      for node in t.walk():
        if isinstance(node,(exp.EQ,exp.NEQ,exp.GT,exp.GTE,exp.LT,exp.LTE,exp.In,exp.Between)):
            cols=list(node.find_all(exp.Column));literals=list(node.find_all(exp.Literal))
            for col in cols:
                for literal in literals:
                    if literal.is_string:text_columns.add(col.name.casefold());v=literal.this
                    else:
                        try:v=float(literal.this)
                        except ValueError:continue
                        if not (-1e9<=v<=1e9):continue
                    if v not in values[col.name.casefold()]:values[col.name.casefold()].append(v)
    columns=[{'name':name,'type':'TEXT' if name in text_columns else 'REAL','predicate_values':values[name][:16]} for name in names]
    mapping={name:'t'+str(i) for i,name in enumerate(sorted(physical))}
    translated={'sqlite':[],'duckdb':[]}
    for t in trees:
        t=t.copy()
        for tab in t.find_all(exp.Table):
            key=table_key(tab)
            if key in mapping:
                old=tab.this.copy();tab.set('this',exp.to_identifier(mapping[key]));tab.set('db',None);tab.set('catalog',None)
                if not tab.alias:tab.set('alias',exp.TableAlias(this=old))
        for col in t.find_all(exp.Column):col.set('db',None);col.set('catalog',None)
        for engine in translated:translated[engine].append(t.sql(dialect=engine,unsupported_level=ErrorLevel.RAISE))
    contract={'tables':[{'source_name':name,'name':mapping[name]} for name in sorted(physical)],'columns':columns,'schema_assumption':'Every physical table has the same union of referenced columns; types are authored TEXT/REAL. No keys, FDs or NOT NULL constraints inferred. This is not an original source schema.','result_semantics':'bag of value tuples and output arity; column aliases and ORDER BY without LIMIT ignored','decoded_layout_escapes':changes,'translation':'Source dialect parsed, namespaces mapped to t0... with original aliases, canonical SQLite/DuckDB SQL generated; source SQL is not executed unchanged.','target_sql_sha256':{k:[hashlib.sha256(s.encode()).hexdigest() for s in v] for k,v in translated.items()}}
    return contract,translated

def load_cases():
    rows=[]
    for workload,dialect in FILES.items():
      path=ROOT/f'sources/upstream/Datasets/Tasks/equi_{workload}.csv'
      with path.open(newline='',encoding='utf-8-sig') as f:
       for index,row in enumerate(csv.DictReader(f),1):
        a,b=row['SQL_Statement'],row['Equivalent_Queries'];case={'id':f'{workload}:{index:04d}','workload':workload,'source_row':index,'source_file':f'Datasets/Tasks/equi_{workload}.csv','source_file_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'pair_sha256':digest([a,b]),'source_label':row['Equivalent or not'].strip(),'source_transformation':row['Modification_Method'].strip(),'source_dialect_assumed':dialect}
        try:
            contract,sql=parse_contract(a,b,dialect);case.update(static_state='prepared_translated_contract',contract=contract,contract_sha256=digest(contract));case['private_sql']=sql
        except Exception as error:case.update(static_state='outside_prepared_scope',static_reason=(str(error) if isinstance(error,ValueError) else type(error).__name__),static_error_sha256=hashlib.sha256(str(error).encode()).hexdigest())
        rows.append(case)
    assert len(rows)==650
    return rows
if __name__=='__main__':
    rows=load_cases();public=[{k:v for k,v in c.items() if k!='private_sql'} for c in rows]
    (ROOT/'inputs/cohort-manifest.json').write_text(json.dumps(public,indent=2,ensure_ascii=False)+'\n')
    (ROOT/'sources/prepared-private.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
    from collections import Counter
    print(Counter(c['static_state'] for c in rows))
    print(Counter(c.get('static_reason','prepared') for c in rows).most_common(12))
