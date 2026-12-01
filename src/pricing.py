def calculate_total(subtotal_cents, member=False, coupon=None) -> int:
    """Return merchandise plus shipping, with discounts rounded down in cents."""
    if type(subtotal_cents) is not int or subtotal_cents < 0:
        raise ValueError("subtotal_cents must be a nonnegative built-in int")
    if type(member) is not bool:
        raise ValueError("member must be a built-in bool")
    if coupon is not None:
        if type(coupon) is not str:
            raise ValueError("coupon must be None or a built-in str")
        if coupon not in ("SAVE10", "LESS500"):
            raise ValueError("unknown coupon")

    if subtotal_cents == 0:
        return 0

    percentage = 0
    if member:
        percentage = 5
    if coupon == "SAVE10":
        percentage = 10
    merchandise_cents = subtotal_cents - subtotal_cents * percentage // 100
    if coupon == "LESS500":
        merchandise_cents = max(0, merchandise_cents - 500)

    shipping_cents = 599
    if merchandise_cents >= 5000:
        shipping_cents = 0
    return merchandise_cents + shipping_cents
