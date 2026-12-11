import pytest
from src.cart import apply_coupon

def test_save10_takes_ten_percent():
    assert apply_coupon(1000, "SAVE10") == 900

def test_save10_is_capped_at_500():
    assert apply_coupon(8000, "SAVE10") == 7500

def test_code_is_case_insensitive():
    assert apply_coupon(1000, " save10 ") == 900

def test_unknown_code_raises():
    with pytest.raises(ValueError):
        apply_coupon(1000, "FREE100")
