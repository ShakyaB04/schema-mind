import pytest
from schemamind.db import create_demo_database, open_readonly, run_readonly_query

def test_demo_database_is_read_only(tmp_path):
    path = create_demo_database(tmp_path / "demo.sqlite")
    with open_readonly(path) as con:
        assert con.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 5
        with pytest.raises(Exception):
            con.execute("DELETE FROM customers")

def test_query_row_cap(tmp_path):
    path = create_demo_database(tmp_path / "demo.sqlite")
    with open_readonly(path) as con:
        rows = run_readonly_query(con, "SELECT * FROM customers ORDER BY customer_id", max_rows=2)
    assert len(rows) == 2
