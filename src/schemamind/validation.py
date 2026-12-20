from __future__ import annotations
import re
import sqlglot
from sqlglot import exp

FORBIDDEN_WORDS = re.compile(r"\\b(insert|update|delete|drop|alter|create|replace|pragma|attach|detach|vacuum|reindex|with\\s+recursive)\\b", re.I)
class SQLValidationError(ValueError): pass

def validate_select_sql(sql: str, allowed_tables: set[str], max_rows: int = 200) -> str:
    """Conservative SELECT-only policy; SQLite read-only mode is a second layer."""
    candidate = re.sub(r"^\\x60\\x60\\x60(?:sql)?\\s*|\\s*\\x60\\x60\\x60$", "", sql.strip(), flags=re.I).strip()
    if not candidate: raise SQLValidationError("The model returned an empty query.")
    if FORBIDDEN_WORDS.search(candidate): raise SQLValidationError("Only read-only SELECT queries are permitted.")
    try: statements = [s for s in sqlglot.parse(candidate, read="sqlite") if s is not None]
    except sqlglot.errors.ParseError as exc: raise SQLValidationError(f"SQL could not be parsed: {exc}") from exc
    if len(statements) != 1: raise SQLValidationError("Exactly one SQL statement is required.")
    tree = statements[0]
    if not isinstance(tree, exp.Select): raise SQLValidationError("Only a single SELECT statement is permitted.")
    for node in tree.walk():
        if isinstance(node,(exp.Insert,exp.Update,exp.Delete,exp.Create,exp.Drop,exp.Alter,exp.Command)):
            raise SQLValidationError("The query contains a prohibited operation.")
    referenced = {t.name.lower() for t in tree.find_all(exp.Table)}
    unknown = referenced - {t.lower() for t in allowed_tables}
    if unknown: raise SQLValidationError(f"Query references unknown tables: {', '.join(sorted(unknown))}")
    if not tree.args.get("limit"): tree = tree.limit(max_rows)
    return tree.sql(dialect="sqlite")
