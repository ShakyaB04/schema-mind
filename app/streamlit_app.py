from pathlib import Path
import sys

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from schemamind.db import create_demo_database
from schemamind.pipeline import answer_question

DB = ROOT / "data" / "demo" / "retail_demo.sqlite"
if not DB.exists():
    create_demo_database(DB)

st.set_page_config(page_title="SchemaMind", page_icon="🧠", layout="wide")
st.title("SchemaMind")
st.caption("Ask questions about a relational database in natural language.")

with st.sidebar:
    st.subheader("Configuration")
    backend = st.selectbox("SQL generation backend", ["demo", "huggingface"])
    max_rows = st.slider("Maximum rows", min_value=10, max_value=200, value=100, step=10)
    st.info("Local synthetic SQLite demo. Queries execute read-only.")

question = st.text_input("Your question", placeholder="Show revenue by product")
if st.button("Generate and run SQL", type="primary", disabled=not question.strip()):
    try:
        with st.spinner("Inspecting schema, generating SQL and validating query..."):
            result = answer_question(question, DB, backend=backend, max_rows=max_rows)
        st.success(f"Completed in {result['latency_seconds']:.2f}s · {result['backend']}")
        st.caption("Schema context: " + ", ".join(result["schema_context"]))
        st.code(result["sql"], language="sql")
        if result["rows"]:
            st.dataframe(pd.DataFrame(result["rows"]), use_container_width=True)
        else:
            st.warning("The query executed successfully but returned no rows.")
        if result.get("note"):
            st.caption(result["note"])
    except Exception as exc:
        st.error(str(exc))

with st.expander("Example questions"):
    st.markdown("- Show revenue by product\n- Show customers and their order counts\n- Which country has the highest sales revenue?")
