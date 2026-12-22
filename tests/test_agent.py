import pytest
from backend.agent import safe_calculate

def test_calculator():
    assert safe_calculate("2 + 3 * 4") == 14

def test_rejects_code():
    with pytest.raises(ValueError):
        safe_calculate("__import__('os').system('echo no')")
