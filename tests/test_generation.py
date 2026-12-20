import pytest
from schemamind.generation import DemoGenerator

def test_demo_generator_supports_documented_country_ranking():
    result = DemoGenerator().generate("Which country has the highest sales revenue?", "customers, orders, order_items")
    assert "LIMIT 1" in result.sql.upper()
    assert result.backend == "deterministic-demo"

def test_demo_generator_does_not_fabricate_unknown_answer():
    with pytest.raises(ValueError, match="supports only documented examples"):
        DemoGenerator().generate("What is the best supplier?", "customers, orders")
