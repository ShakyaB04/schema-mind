# Evaluation protocol

## Goal
Measure whether the system can retrieve the relevant schema, generate a valid query, execute it successfully, and return the expected result. Separate pipeline reliability from model quality.

## Current benchmark
The bundled benchmark contains three questions over a small synthetic SQLite retail database. This is a smoke-test dataset only. It is not sufficient to claim general Text-to-SQL capability.

## Metrics to report
- **Generation success:** a non-empty SQL candidate was returned.
- **Validation pass rate:** generated candidate passed the SQL policy checks.
- **Execution success:** query executed without an error.
- **Exact result match:** returned rows match the gold result rows after order-independent canonicalisation.
- **Latency:** end-to-end wall-clock time per question.
- **Failure category:** retrieval, generation, parse, policy, execution, or result mismatch.

Exact SQL string match is not the primary metric because equivalent SQL can differ syntactically.

## Experimental comparison
Compare the deterministic demo backend only as a pipeline fixture. For model comparison, use the same question set and database snapshot for each model. Report model ID, Transformers version, dtype, device, max-new-token setting, and hardware.

Add test cases for paraphrases, single-table filters and aggregations, multi-table joins, date/numeric filters, ambiguous wording, unknown columns/tables, and unsafe write/DDL/pragma requests.

## Reporting rules
- Include all benchmark cases and failed generations in the denominator.
- Do not tune prompts against the final test set.
- Keep a held-out set if the benchmark grows.
- Publish raw per-case outputs as well as aggregate metrics.
- State that the current small benchmark is illustrative.
