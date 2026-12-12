"""Independently authored checks, kept separate from the released cohort."""
from study.contracts import parse_contract
CONTROL_SQL = [
 ('identity', 'SELECT x FROM a', 'SELECT x FROM a', False),
 ('predicate_identity', 'SELECT x FROM a WHERE x > 0', 'SELECT x FROM a WHERE 0 < x', False),
 ('alias', 'SELECT x AS before FROM a', 'SELECT x AS after FROM a', False),
 ('double_not', 'SELECT x FROM a WHERE x IS NOT NULL', 'SELECT x FROM a WHERE NOT (x IS NULL)', False),
 ('projection_change', 'SELECT x FROM a', 'SELECT x + 1 FROM a', True),
 ('null_change', 'SELECT x FROM a', 'SELECT x FROM a WHERE x IS NOT NULL', True),
 ('boundary_change', 'SELECT x FROM a WHERE x >= 1', 'SELECT x FROM a WHERE x > 1', True),
 ('duplicate_change', 'SELECT x FROM a', 'SELECT DISTINCT x FROM a', True),
 ('join_duplicate', 'SELECT a.x FROM a JOIN b ON a.x = b.x', 'SELECT a.x FROM a WHERE a.x IN (SELECT x FROM b)', True),
 ('arity', 'SELECT x FROM a', 'SELECT x, x FROM a', True),
]
def controls():
    result = []
    for name, a, b, expected in CONTROL_SQL:
        contract, queries = parse_contract(a, b, 'sqlite')
        result.append({'id':'control:' + name, 'contract':contract, 'private_sql':queries, 'expected_witness':expected})
    return result
