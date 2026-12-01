import json
from pathlib import Path
import pytest
from src.pricing import calculate_total
CASES=json.loads(Path(__file__).with_name("cases.json").read_text())
@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_contract(case):
    if case.get("error"):
        with pytest.raises(ValueError):
            calculate_total(*case["args"])
    else:
        actual=calculate_total(*case["args"])
        assert type(actual) is int
        assert actual == case["expected"]

@pytest.mark.parametrize("n", [0,1,4999,5000,10001])
def test_defaults(n):
    assert calculate_total(n) == calculate_total(n, False, None)

def test_builtin_subclasses_rejected():
    class IntChild(int): pass
    class StrChild(str): pass
    for args in [(IntChild(10),False,None),(10,False,StrChild("SAVE10")),(0,False,StrChild("SAVE10"))]:
        with pytest.raises(ValueError): calculate_total(*args)
