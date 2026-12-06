"""Comparison semantics for a graph query WHERE predicate."""
import fnmatch
from operator import eq, ge, gt, le, lt, ne
from typing import Protocol


class _Comparison(Protocol):
    def __call__[T: (float, str)](self, left: T, right: T, /) -> bool: ...


_COMPARISONS: dict[str, _Comparison] = {"=": eq, "!=": ne, ">": gt, "<": lt, ">=": ge, "<=": le}


def matches_condition(field_val: object, operator: str, raw_value: str) -> bool:
    if operator == "LIKE":
        return fnmatch.fnmatch(str(field_val), raw_value)
    compare = _COMPARISONS.get(operator)
    if isinstance(field_val, (int, float)):
        try:
            number = float(raw_value)
        except ValueError:
            return str(field_val) == raw_value
        return compare(field_val, number) if compare else False
    return compare(str(field_val), raw_value) if compare else False
