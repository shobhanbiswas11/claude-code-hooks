def subtotal(items):
    """items: list of (price, qty). Returns the total in rupees."""
    return sum(price * qty for price, qty in items)
