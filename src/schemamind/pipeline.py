from pathlib import Path
from time import perf_counter
from contextlib import closing
from .db import open_readonly,get_schema,run_readonly_query
from .retrieval import retrieve_schema,format_schema
from .generation import get_generator
from .validation import validate_select_sql

def answer_question(question: str, db_path: str | Path, backend: str="demo", max_rows: int=200) -> dict:
    if not question.strip(): raise ValueError("Please enter a question.")
    start=perf_counter()
    with closing(open_readonly(db_path)) as con:
        schema=get_schema(con); subset=retrieve_schema(question,schema) or schema
        generated=get_generator(backend).generate(question,format_schema(subset))
        sql=validate_select_sql(generated.sql,set(schema),max_rows=max_rows)
        rows=run_readonly_query(con,sql,max_rows=max_rows)
    return {"question":question,"sql":sql,"rows":rows,"backend":generated.backend,"note":generated.note,"schema_context":list(subset),"latency_seconds":round(perf_counter()-start,4)}
