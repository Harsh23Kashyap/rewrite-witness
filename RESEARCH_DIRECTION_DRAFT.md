# SQL equivalence contracts and replayable witnesses — design draft

This draft is not a frozen experiment and does not establish results. Read the implementation and input semantics before finalizing the protocol. No SQL or LLM scoring has been run.

## Intended contribution

Extend the paper's equivalence task with executable evidence under an explicit SQL contract. A witness records two different results on the same admissible database. It refutes equivalence only for that dialect, schema, constraints and result semantics. Not finding a witness is unresolved, not equivalent. This can help users review a proposed query rewrite before relying on it.

## Preserve the full supplied scope

The pinned upstream release has650 equivalence pairs (150 Join-Order,250 SDSS,250 SQLShare). Give every row a stable source file/row/hash identity and a disposition; do not silently discard difficult queries, dialect errors, absent schemas or unsupported functions. Distinguish structural mismatch, parse/execute failure, found witness, no witness within budget, and outside the implemented semantics. Published labels and historic model predictions are source annotations, not independent truth.

Inventory SQL dialects, query types and required schema information before selecting any executable cohort. A source pair executed unchanged is distinct from a deterministic translation or an authored transformation inspired by it. Preserve each edit, original hash and exclusion reason. Never repair a source query silently. Missing original schemas are a material limitation; do not infer keys or functional dependencies merely from names such as id.

## Prospective comparison to design

Compare a fixed-budget generic generator, a strong predicate-aware generator and a targeted boundary-case generator under the same engine-evaluation budget. Investigate NULLs, duplicates, joins versus IN/EXISTS, projections, aggregation and ordered/limited results. Include declared key/NOT NULL constraints where justified, and separate unconstrained authored contracts from verified source schemas. Use independently executed outputs from two engines or a separate relational evaluator where semantics overlap. Different engine behavior is its own finding, not an automatically accepted counterexample.

Freeze all input hashes, eligibility, generators, budgets, case ordering, metric definitions, validation and failure policy before searching/scoring. The primary metric must be a registered bounded witness-yield comparison, not accuracy against unverified equivalence labels. Group dependence by source query/template. Report failures, unresolved cases and unsupported coverage beside yields. A small authored control suite should have independently known equivalence/non-equivalence and be kept separate from the released-query analysis. Do not claim universal equivalence from finite testing or promote posthoc cases as primary evidence.

## Useful application

A polished replay desk should show the contract, witness tables and differing outputs; let a reviewer inspect why the assumption matters; and export a replayable review. Offer separate authored examples that can be executed locally. A file picker can let a user inspect a locally acquired source CSV without uploading it. The public site must not bundle an unlicensed full upstream dataset or lengthy source code/query text. Own aggregate results, source hashes/identities and independently authored replay data can remain public with clear attribution and limits. Determine rights and source access before final publication packaging.

No mail or connected-Gmail action is authorized by this draft. Preserve the original294 contacted-professor exclusion and existing completed projects.
