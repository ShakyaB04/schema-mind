from __future__ import annotations
import re
from collections import Counter

STOPWORDS = {"the", "and", "for", "with", "from", "show", "give", "what", "which", "are", "was", "were", "that", "this", "all", "each", "how", "much", "many", "total", "please", "me", "of", "in", "on", "by", "to"}

def tokenize(text: str) -> list[str]:
    tokens = [t for t in re.findall(r"[a-zA-Z_]+", text.lower()) if len(t) > 1 and t not in STOPWORDS]
    return [t[:-1] if t.endswith("s") and len(t) > 3 else t for t in tokens]

def retrieve_schema(question: str, schema: dict, limit: int = 4) -> dict:
    """Transparent lexical baseline with foreign-key neighbour expansion."""
    q = Counter(tokenize(question))
    scored = []
    for table, columns in schema.items():
        tokens = tokenize(table)
        for col in columns:
            tokens.extend(tokenize(col["name"]))
        score = sum(q[t] for t in tokens)
        if score:
            scored.append((score, table))
    scored.sort(key=lambda x: (-x[0], x[1]))
    chosen = [table for _, table in scored[:limit]]
    if not chosen:
        return {}
    neighbours = {table: set() for table in schema}
    for table, columns in schema.items():
        for col in columns:
            ref = col.get("references")
            if ref:
                parent = ref.split(".", 1)[0]
                if parent in schema:
                    neighbours[table].add(parent)
                    neighbours[parent].add(table)
    expanded, frontier = list(chosen), list(chosen)
    for _ in range(2):
        nxt = []
        for table in frontier:
            for neighbour in sorted(neighbours[table]):
                if neighbour not in expanded:
                    expanded.append(neighbour); nxt.append(neighbour)
        frontier = nxt
    return {table: schema[table] for table in expanded}

def format_schema(subset: dict) -> str:
    lines = []
    for table, columns in subset.items():
        fields = ", ".join(f"{c['name']} {c['type']}" + (f" REFERENCES {c['references']}" if c.get("references") else "") for c in columns)
        lines.append(f"{table}({fields})")
    return "\n".join(lines) if lines else "No matching tables found; inspect the full schema."
