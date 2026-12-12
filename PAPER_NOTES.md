# Rachel Pottinger — SQL-understanding study intake

Historical intake notes, written before the experiment. For the completed extension see PROTOCOL.md, results/summary.json and README.md.

Selected paper: Ananya Rahaman, Anny Zheng, Mostafa Milani, Fei Chiang and Rachel Pottinger, *Evaluating SQL Understanding in Large Language Models*, EDBT2025, pp909–921, DOI10.48786/edbt.2025.74.

Publisher PDF: https://openproceedings.org/2025/conf/edbt/paper-211.pdf
Source repository: https://github.com/AnanyaRahaman/LLMs_SQL_Understanding
Pinned source commit: f695ca2546a7517a0146e06d060adb50307b6cd6

## Actual reading coverage

The13-page publisher paper was read through all1103 extracted layout lines, including references. Rendered pages4,5,7,9,10,11 were inspected, covering Figures1–11 and the principal query listings/tables. The malformed extracted histogram text was resolved through the rendered pages. No figure digitization or reproduction of original model calls is claimed. Not every cited work was read.

The upstream top-level README393lines was read to EOF; an initially truncated middle section was reread explicitly. Code/README.md, Datasets/README.md and Datasets/Tasks/README.md were also read. The three code cells of Code/llms_interaction.ipynb were subsequently read through the203-line extracted code with credential lines redacted. Notebook outputs, the Transformer/statistics/results notebooks and Java parser remain unread, and no notebook was executed. All three released equivalence CSVs were structurally inventoried (headers, row counts, first records), not read completely: Join-Order150, SDSS250, SQLShare250. The first records and their labels/predictions have been viewed; any new protocol must not imply complete blindness to published outcomes.

## What the paper measures

Five SQL task families: syntax errors, missing tokens, equivalence, runtime prediction and explanations. Binary and type/location variants are distinct. Source query workloads include SDSS2023, SQLShare, Join-Order and Spider (explanation only). Query transformations are used to author labels. Prompts were selected through small mock trials; responses undergo automated/manual extraction. Model outputs and publication tables are historical, not measurements of current models.

The study considers schema-free prompts/parsing because access to original schemas is limited and SQLShare spans independent databases. It acknowledges that schema-aware DBMS baselines would have additional information. Runtime labels use a500ms threshold and should not be read as hardware-independent costs. Explanations are qualitatively assessed; they are not a quantitative benchmark of faithfulness. Associations with query length or complexity do not establish causes of model error. Parameter-count/model-provider and training-focus claims in the paper are not independently verified here and must not be repeated as established facts.

## Extension question, not an outcome

An equivalence judgment needs a dialect, result semantics (bags versus sets, ordering), schema and integrity assumptions. The paper defines equivalence over all database instances, while its examples include rewrites (join→IN/EXISTS, swapped nesting, UNION) whose validity can depend on keys, duplicates, selected columns or other constraints. Missing schemas make these conditions important. A concrete execution witness can refute equivalence under a declared contract; failure to find one is not a proof of equivalence.

A useful extension would provide a source-bound equivalence review desk: keep source row identity, show the necessary contract, compare a fixed-budget generic database generator with targeted boundary-case witnesses, retain exact query outputs and let a reviewer export a replayable case. Include equivalent controls, realistic constraints and two independently implemented execution/evaluation paths where feasible. An unsatisfiable fixture, parse failure, missing schema or unsupported syntax must not be called a semantic counterexample. Do not quietly translate dialects, repair source queries, or infer real SDSS constraints from names. A bounded authored reproduction of a transformation must stay separate from an unchanged released query pair.

No own witness search, LLM evaluation, benchmark-label correction, protocol freeze or empirical result exists yet. The hypotheses above arise from reading published examples and README transformations, not a completed audit. The entire released cohort and selection/exclusion rules must be fixed prospectively before scoring.

## Rights and source boundary

The paper is CC BY-NC-ND4.0 and remains a private reference with public links. No explicit source/data license was found in the repository inventory. Do not vendor the complete dataset, notebooks, parser or long source queries into a new public repository without an applicable right. A private analysis can acquire the pinned files and publish own aggregate findings, hashes, source row identifiers and separately authored examples, while preserving attribution and uncertainty. Public availability alone is not a redistribution license.

Official UBC faculty profile and personal site confirm current professor status and the research fit (data exploration, aggregation feedback and query assistance). No outreach is part of this project.

Source interaction caveat: the inspected cell headed llama3 calls meta/llama-2-70b-chat. The notebook demonstrates syntax/missing-token tasks and does not establish the exact execution provenance of all paper equivalence predictions. Do not relabel historical model results or infer which model actually produced a published row from that example cell alone.
