from schemamind.db import create_demo_database, get_schema, open_readonly
from schemamind.retrieval import retrieve_schema, format_schema

def test_retrieval_adds_join_neighbours(tmp_path):
    path = create_demo_database(tmp_path / "demo.sqlite")
    with open_readonly(path) as con:
        schema = get_schema(con)
    result = retrieve_schema("Show revenue by product", schema)
    assert "products" in result
    assert "order_items" in result
    assert "orders" in result
    assert "REFERENCES" in format_schema(result)
