from pathlib import Path
import argparse
import json
import sys

from schemamind.pipeline import answer_question

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "demo" / "retail_demo.sqlite"
BENCH = ROOT / "data" / "benchmark.json"
OUT = ROOT / "reports" / "benchmark_results.json"

def canonical(rows):
    return sorted([tuple(sorted(row.items())) for row in rows], key=str)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", choices=["demo", "huggingface"], default="demo")
    args = parser.parse_args()
    if not DB.exists():
        print("Run python scripts/init_demo_db.py first.")
        sys.exit(1)
    cases = json.loads(BENCH.read_text(encoding="utf-8"))
    results = []
    for case in cases:
        item = {"id": case["id"], "question": case["question"]}
        try:
            out = answer_question(case["question"], DB, backend=args.backend)
            item.update({
                "status": "ok",
                "backend": out["backend"],
                "sql": out["sql"],
                "execution_success": True,
                "exact_result_match": canonical(out["rows"]) == canonical(case["expected_rows"]),
                "latency_seconds": out["latency_seconds"],
            })
        except Exception as exc:
            item.update({
                "status": "error",
                "error": str(exc),
                "execution_success": False,
                "exact_result_match": False,
            })
        results.append(item)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"backend": args.backend, "cases": results}, indent=2), encoding="utf-8")
    count = len(results)
    print(f"Cases: {count}; execution success: {sum(x['execution_success'] for x in results)}/{count}; "
          f"exact result match: {sum(x['exact_result_match'] for x in results)}/{count}")
    print(f"Detailed results: {OUT}")

if __name__ == "__main__":
    main()
