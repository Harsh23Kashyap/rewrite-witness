# Query rewrite witness study — prospective protocol

This is a new bounded diagnostic inspired by Rahaman et al., EDBT 2025, not a reproduction of the paper's LLM experiments. Published annotations have been seen during reading. No own engine outcomes were inspected before this freeze.

## Cohort and contracts

Retain all 650 equivalence pairs from pinned upstream f695ca2546a7517a0146e06d060adb50307b6cd6. Static preparation currently covers 276; 374 receive explicit unsupported dispositions. Do not change eligibility after execution. The input manifest binds file, row, raw-pair hash and translated-contract hash.

These are authored superset schemas: every physical table receives the union of referenced columns, REAL unless string comparisons suggest TEXT; no inferred keys, constraints or original schema claims. This can make formerly unambiguous columns ambiguous. Namespaces are remapped, and SQLGlot translates the explicitly assumed source dialect into SQLite and DuckDB. Literal layout escapes and Excel carriage-return escapes are decoded only outside quoted values/identifiers. Unsupported functions/windows/LIMIT/collation/LIKE are excluded. This is not unchanged source execution or an audit of the original datasets' ground truth.

Compare bags of value tuples plus arity; ignore output aliases and ordering without LIMIT. Numeric outputs are rounded to eight decimal places then represented with 12 significant digits. Results therefore concern this normalization, not arbitrary numerical SQL semantics. No witness establishes anything about missing real-world constraints.

## Fixed comparison

For each prepared pair, evaluate deterministic generic, predicate-aware and targeted boundary generators, capped at 24 database instances each, with at most two rows per table. All methods begin with the empty instance. Generic values: NULL and small numeric/text values. Predicate values add literal values and numeric ±1 boundaries. Targeted values align keys/literals, vary NULL, duplicate one table, empty one table, or vary one table's values. This is a heuristic comparison, not an optimal solver or an equal-information comparison.

Use both SQLite and DuckDB with extensions/external access disabled. Each query has a nominal 0.5-second interruption deadline and a 2,000-row output limit. Engine errors, output limits and cross-engine disagreements are separate counts. Accept a witness only when both engines agree on each query's normalized output and both distinguish the pair. Stop that method at its first witness. Equal maximum instance budget does not imply equal realized computation.

Primary: targeted-minus-predicate witness fraction across all 276 prepared pairs; also report counts out of all 650. Generic is secondary. Report paired fixes/losses and a descriptive paired bootstrap (10,000 resamples, seed 20261212). Rows from related source templates are dependent; row bootstrap intervals are exploratory, not independent population inference. Source labels never determine correctness. Breakdown by workload and source transformation is descriptive only.

Ten authored control pairs independently specify four equivalent and six non-equivalent cases. No equivalent control may yield a witness. A missed non-equivalent control demonstrates search incompleteness rather than permission to tune. Execute controls first; stop if a false witness occurs. Never tune/rerun a completed cohort to improve yield. Preserve first failures; repair infrastructure transparently with a separately documented amendment if necessary.

## Validation and publication

Independently re-execute every accepted witness on both engines, validate row/type/count limits and reproduce normalized differences. This verifies saved evidence under these contracts, not translation fidelity or original-source schemas. Preserve all first outputs. Full upstream queries/dataset remain private due no explicit repository license. Public release may contain our own code, aggregate results, row IDs/hashes, authored schemas/instance data and normalized outputs; source acquisition is separate. Publish no credentials, notebook outputs or private query text. An application should explain contract assumptions and expose concrete replay tables, output differences and unresolved/error coverage.

No LLM inference, original performance reproduction, mail send or Gmail access is part of this study.
