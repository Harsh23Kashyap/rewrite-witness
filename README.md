# Rewrite Witness

A saved-results desk for reviewing SQL rewrites, inspired by **Evaluating SQL Understanding in Large Language Models**, Rahaman et al., EDBT 2025.

[Open the review desk](https://harsh23kashyap.github.io/rewrite-witness/) · [Paper](https://openproceedings.org/2025/conf/edbt/paper-211.pdf) · [Pinned source](https://github.com/AnanyaRahaman/LLMs_SQL_Understanding/tree/f695ca2546a7517a0146e06d060adb50307b6cd6)

## Finding

Of 650 released equivalence pairs, 276 could be prepared for this explicitly limited diagnostic; 374 remain outside scope. Targeted generation found witnesses for 60 pairs, predicate-aware generation for 55, and generic generation for 40. Targeted versus predicate-aware: 12 gains, 7 losses, +1.81 percentage points; exploratory paired-row bootstrap 95% interval −1.09 to +5.07 pp includes zero. Related source templates are dependent, so this interval is descriptive, not population-level independent inference.

These are **translated queries on authored superset schemas**, not executions against the missing original databases. A witness refutes equivalence only under that contract and output normalization. No witness means unresolved. This is not a reproduction of the paper’s LLM experiments or a correction of its labels.

The separate checker replayed 169 method-level witnesses including authored controls on SQLite and DuckDB. None of four equivalent controls produced a false witness. Every method missed the non-equivalent join-duplication control; predicate-aware generation also missed duplicate removal. Saved first outcomes have not been tuned away.

## Use it

Choose a case and method, inspect generated rows and both output bags, review the contract, add local notes and export a JSON review. The finite explanation has play/pause and static stepping. The page does not execute SQL.

Original query text is acquired separately. The local CSV picker checks the entire file SHA-256 against the pinned release and displays selected queries in memory. It does not upload or persist the file, and exports exclude its source SQL. The default duplicate-removal example uses our independently authored SQL.

## Verify saved evidence

Python 3.11 and Node 22 were used. The first run used Python 3.11.14, SQLite 3.53.4 and DuckDB 2.0.1. Replay on another SQLite version is an additional environment check, not the original run.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m study.acquire
.venv/bin/python check_release.py
.venv/bin/python -m study.check_saved
node study/check_site.mjs
python3 -m http.server 4442 --directory website
```

`study.acquire` downloads only the three pinned reference CSVs into ignored `sources/` and verifies their hashes. The upstream repository has no explicit license, so those CSVs, long source queries, notebooks and parser are not bundled here. The paper PDF is linked, not redistributed. Own code, instance data, source identities and aggregate results are separate from upstream material. Chivo font files retain their SIL OFL notices.

`PROTOCOL.md`, `inputs/freeze.json` and the Git history precede the first engine search. `results/first-outcomes.jsonl` retains all 660 records, including ten separate authored controls. `results/first-results-seal.json` protects first outputs. `study/run.py` refuses to overwrite existing outcomes. To run a new experiment, use a separate checkout/output location and record it as a new run; do not replace these first outputs.

The website is a public saved-evidence viewer. It is not a production query verifier, an equivalence proof or a claim that the targeted generator improves generally. See the protocol and intake reading notes for exact coverage and limitations.
