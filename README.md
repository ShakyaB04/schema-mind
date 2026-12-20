# SchemaMind

**A schema-aware natural-language interface for relational databases.**

SchemaMind explores how natural-language questions can be translated into validated, read-only SQL. It combines database schema introspection, schema retrieval, a replaceable model backend, SQL parsing, safe execution, and execution-based evaluation.

> **Status:** Portfolio MVP in active development. The deterministic demo is deliberately limited to documented examples. Local LLM performance is experimental and must be measured before making accuracy claims.

## Why this project?

Business users often know what they want to ask but do not know the schema or SQL required to retrieve the answer. A useful Text-to-SQL system must do more than generate a plausible query: it must identify relevant tables, handle joins, reject unsafe statements, execute correctly, and expose failures.

## MVP features

- Local SQLite retail database with customers, orders, products, and order items.
- Schema introspection, including primary keys and foreign-key relationships.
- Keyword-based schema retrieval with relationship expansion.
- Replaceable generation backends: deterministic examples and optional Hugging Face Transformers (Qwen3-0.6B).
- SQLGlot parsing, SELECT-only policy, table allow-list, and result-row cap.
- Read-only SQLite connection and query execution budget.
- Small gold-result benchmark with execution and exact-result checks.
- Streamlit interface.

## Architecture

~~~mermaid
flowchart TD
    A[User question] --> B[Inspect database schema]
    B --> C[Retrieve relevant tables and relationships]
    C --> D[Build model prompt]
    D --> E[Generation backend]
    E --> F[SQL parser and policy checks]
    F --> G[Read-only SQLite execution]
    G --> H[Result table]
    E --> I[Benchmark and error analysis]
    F --> I
    G --> I
~~~

## Quick start (Windows PowerShell)

Python 3.11 is recommended.

~~~powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
python scripts\init_demo_db.py
pytest -q
python scripts\run_benchmark.py --backend demo
streamlit run app\streamlit_app.py
~~~

The deterministic demo backend only recognises the example questions shown in the app. It exercises the pipeline without model downloads; it is **not** an LLM.

## Optional local Hugging Face model

Install PyTorch using the official selector for your OS and CUDA setup, then install the optional dependencies:

~~~powershell
pip install -e ".[llm]"
$env:SCHEMAMIND_MODEL = "Qwen/Qwen3-0.6B"
python scripts\run_benchmark.py --backend huggingface
~~~

The first run downloads model files. The RTX 3050 in the development laptop has 4 GB VRAM, so the adapter reserves a conservative GPU budget and may place some weights on CPU. Performance and memory use depend on the PyTorch/CUDA build, available memory, context length, and other running applications. If CUDA placement fails, set SCHEMAMIND_DEVICE=cpu (slower). Do not assume this small model will be accurate at Text-to-SQL.

## Safety model

This is a local demonstration, not a production database gateway. The pipeline parses one SQL statement, permits a SELECT query, checks referenced table names against the discovered schema, adds a row cap, and uses a read-only SQLite connection. SQLite query-only mode and a progress-handler time budget provide additional safeguards.

SQL parsing is not a complete security boundary. A production system would need stronger controls such as database-side least-privilege roles, query-cost controls, statement timeouts, robust identifier handling, audit logging, tenant isolation, and security review. Do not connect this demo to production data or expose database credentials.

## Evaluation

~~~powershell
python scripts\run_benchmark.py --backend demo
# After installing the optional model dependencies and downloading the model:
python scripts\run_benchmark.py --backend huggingface
~~~

For each case, the benchmark records validation, execution success, exact-result match, and latency. The bundled benchmark is intentionally small and hand-written; it is useful for debugging, not a generalisation claim. Extend it with paraphrases, filters, joins, nested questions, ambiguous requests, and negative/safety cases.

## Project layout

~~~text
app/                    Streamlit interface
data/benchmark.json     Gold questions and expected result rows
data/demo/              Generated local SQLite database (gitignored)
docs/                   Design decisions and evaluation protocol
scripts/                Database setup and benchmark runner
src/schemamind/         Schema retrieval, model adapters, validation, execution
tests/                  Unit tests
~~~

## Attribution and licences

- Review the [Qwen3-0.6B model card](https://huggingface.co/Qwen/Qwen3-0.6B) and licence before commercial use or redistribution.
- Original project code is MIT licensed (see LICENSE).
- Third-party dependencies retain their own licences.

## Limitations and next steps

- Schema retrieval is keyword-based; BM25 or embedding retrieval is a future comparison.
- The 0.6B model may generate invalid or incorrect SQL; report measured results, including failures.
- The benchmark is small and must be expanded for credible evaluation.
- Join-path planning, richer ambiguity detection, PostgreSQL support, and stronger security controls are future work.

## Author

Shakya Bhattacharyya
