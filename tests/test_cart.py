from src.cart import subtotal

def test_subtotal():
    assert subtotal([(100, 2), (50, 1)]) == 250

def test_empty():
    assert subtotal([]) == 0
