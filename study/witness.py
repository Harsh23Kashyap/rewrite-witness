"""Bounded dual-engine execution on explicitly authored database instances."""
import collections
import hashlib
import json
import math
import random
import sqlite3
import threading
import time
import duckdb

METHODS = ('generic', 'predicate', 'boundary')
BUDGET = 24
MAX_ROWS = 2000

def quote(name):
    return '"' + name.replace('"', '""') + '"'

def instances(case, method):
    seed = int(hashlib.sha256((case['id'] + ':' + method).encode()).hexdigest()[:16], 16)
    rng = random.Random(seed)
    contract = case['contract']
    columns = contract['columns']
    tables = contract['tables']
    for trial in range(BUDGET):
        database = {}
        for table_index, table in enumerate(tables):
            count = 0 if trial == 0 else rng.randint(0, 2)
            if method == 'boundary' and trial:
                count = 1
                if trial % 6 == 1 and table_index == trial % len(tables): count = 0
                if trial % 6 == 2 and table_index == trial % len(tables): count = 2
            rows = []
            for row_index in range(count):
                row = []
                for column_index, column in enumerate(columns):
                    base = [None, 'a', 'b', ''] if column['type'] == 'TEXT' else [None, -2, -1, 0, 1, 2]
                    literals = column['predicate_values']
                    compatible = [v for v in literals if isinstance(v, str) == (column['type'] == 'TEXT')]
                    pool = base if method == 'generic' else base + compatible
                    if column['type'] != 'TEXT' and method != 'generic':
                        pool += [v + delta for v in compatible for delta in (-1, 1)]
                    value = rng.choice(pool)
                    if method == 'boundary':
                        anchor = compatible[(trial // 6) % len(compatible)] if compatible else ('a' if column['type'] == 'TEXT' else 1)
                        value = anchor
                        if trial % 6 == 3 and column_index == trial % len(columns): value = None
                        if trial % 6 == 4 and table_index == trial % len(tables) and column['type'] != 'TEXT': value = anchor + 1
                        if trial % 6 == 5 and table_index == trial % len(tables): value = 'b' if column['type'] == 'TEXT' else -1
                    row.append(value)
                rows.append(row)
            database[table['name']] = rows
        yield database

def normalize(rows):
    result = []
    for row in rows:
        values = []
        for value in row:
            if value is None: values.append(('null', ''))
            elif isinstance(value, (int, float)):
                if not math.isfinite(float(value)): raise ValueError('nonfinite_output')
                values.append(('number', format(round(float(value), 8), '.12g')))
            elif isinstance(value, str): values.append(('text', value))
            else: raise ValueError('outside_output_type')
        result.append(tuple(values))
    return sorted(result)

class Executor:
    def __init__(self, case):
        self.case = case
        self.sqlite = sqlite3.connect(':memory:')
        self.sqlite.enable_load_extension(False)
        self.duck = duckdb.connect(':memory:', config={'threads': 1, 'enable_external_access': False})
        columns = ', '.join(quote(c['name']) + ' ' + c['type'] for c in case['contract']['columns'])
        for table in case['contract']['tables']:
            ddl = 'CREATE TABLE ' + quote(table['name']) + ' (' + columns + ')'
            self.sqlite.execute(ddl)
            self.duck.execute(ddl)
    def close(self):
        self.sqlite.close()
        self.duck.close()
    def evaluate(self, database):
        for table in self.case['contract']['tables']:
            name = table['name']
            rows = database[name]
            for connection in (self.sqlite, self.duck):
                connection.execute('DELETE FROM ' + quote(name))
                if rows: connection.executemany('INSERT INTO ' + quote(name) + ' VALUES (' + ','.join('?' for _ in rows[0]) + ')', rows)
        outputs = {}
        for engine, connection in [('sqlite', self.sqlite), ('duckdb', self.duck)]:
            outputs[engine] = []
            for query in self.case['private_sql'][engine]:
                deadline = time.monotonic() + 0.5
                timer = None
                if engine == 'sqlite': connection.set_progress_handler(lambda: int(time.monotonic() > deadline), 1000)
                else:
                    timer = threading.Timer(0.5, connection.interrupt)
                    timer.start()
                try:
                    cursor = connection.execute(query)
                    arity = len(cursor.description)
                    rows = cursor.fetchmany(MAX_ROWS + 1)
                    if len(rows) > MAX_ROWS: return {'state': 'output_limit'}
                    outputs[engine].append({'arity': arity, 'bag': normalize(rows)})
                except Exception as error:
                    return {'state': 'execution_error', 'engine': engine, 'error_class': type(error).__name__}
                finally:
                    if timer: timer.cancel(); timer.join()
                    else: connection.set_progress_handler(None, 0)
        if outputs['sqlite'] != outputs['duckdb']: return {'state': 'engine_disagreement'}
        return {'state': 'witness' if outputs['sqlite'][0] != outputs['sqlite'][1] else 'same_on_instance', 'outputs': outputs['sqlite']}

def search(case, method):
    counts = collections.Counter()
    executor = Executor(case)
    try:
        for index, database in enumerate(instances(case, method)):
            outcome = executor.evaluate(database)
            counts[outcome['state']] += 1
            if outcome['state'] == 'witness':
                return {'state': 'witness', 'attempts': index + 1, 'counts': dict(counts), 'database': database, 'outputs': outcome['outputs']}
        return {'state': 'unresolved', 'attempts': BUDGET, 'counts': dict(counts)}
    finally: executor.close()
