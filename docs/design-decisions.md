# Design decisions

## 1. Start with SQLite
SQLite keeps the example easy to reproduce and avoids requiring a database server. The schema includes customers, products, orders, and order items, with explicit foreign keys.

## 2. Establish a transparent retrieval baseline
Keyword overlap ranks table and column names, then foreign-key neighbours are added to provide likely join context. This is deliberately interpretable. A later experiment can replace it with BM25 or embedding retrieval and compare schema recall.

## 3. Keep generation replaceable
The pipeline depends on a small generator interface. The deterministic backend supports documented examples so the UI can be tested without model downloads. The Hugging Face adapter is an experimental baseline using Qwen3-0.6B.

The laptop has an RTX 3050 with 4 GB VRAM. This small model is a hardware-conscious starting point, not a claim that a 0.6B model is sufficient for reliable Text-to-SQL. A hosted model can be integrated behind the same interface later.

## 4. Put validation before execution
The generated query is parsed using SQLGlot, restricted to a single SELECT query, checked against known table names, and given a row cap. Execution then uses a read-only SQLite URI, query-only mode, and an approximate SQLite progress-handler time budget.

These are layered demo safeguards, not a production security boundary. SQL parser checks alone are insufficient for production database access.

## 5. Evaluate execution, not just text
The small benchmark stores expected result rows. Execution/result correctness matters more than exact SQL string match because multiple SQL statements can be semantically equivalent.
