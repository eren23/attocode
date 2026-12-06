"""Graph WHERE predicates preserve numeric coercion and text fallbacks."""
import pytest

from attocode_intel.graph_query_parser import GraphQueryExecutor


@pytest.mark.parametrize(("left", "right", "outcomes"), [
    (2, "10", (False, True, False, True, False, True)),
    ("2", "10", (False, True, True, False, True, False)),
    (True, "1", (True, False, False, False, True, True)),
    (False, "False", (True,) * 6),
    (2, "invalid", (False,) * 6),
])
def test_operator_order(left, right, outcomes):
    for operator, expected in zip(("=", "!=", ">", "<", ">=", "<="), outcomes, strict=True):
        assert GraphQueryExecutor._eval_condition(left, operator, right) is expected


@pytest.mark.parametrize(("left", "operator", "value", "expected"), [
    ("src/a.py", "LIKE", "*.py", True),
    (12, "LIKE", "1?", True),
    (False, "!", "False", True),
    (1, "!", "1", False),
    ("a", "!", "a", False),
])
def test_other_operators(left, operator, value, expected):
    assert GraphQueryExecutor._eval_condition(left, operator, value) is expected
