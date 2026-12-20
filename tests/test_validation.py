import pytest
from schemamind.validation import validate_select_sql, SQLValidationError

ALLOWED = {"customers", "orders", "products", "order_items"}

def test_valid_select_gets_row_limit():
    sql = validate_select_sql("SELECT customer_name FROM customers", ALLOWED, max_rows=50)
    assert "LIMIT 50" in sql.upper()

def test_rejects_delete():
    with pytest.raises(SQLValidationError):
        validate_select_sql("DELETE FROM customers", ALLOWED)

def test_rejects_multiple_statements():
    with pytest.raises(SQLValidationError):
        validate_select_sql("SELECT * FROM customers; SELECT * FROM orders", ALLOWED)

def test_rejects_unknown_table():
    with pytest.raises(SQLValidationError):
        validate_select_sql("SELECT * FROM payroll", ALLOWED)

def test_accepts_sql_fenced_candidate():
    sql = validate_select_sql("'''sql\nSELECT customer_name FROM customers\n'''".replace("'''", chr(96) * 3), ALLOWED)
    assert sql.upper().startswith("SELECT")
