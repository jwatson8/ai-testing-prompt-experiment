def calculate_total(subtotal_cents, member=False, coupon=None) -> int:
    if not isinstance(subtotal_cents, int) or type(subtotal_cents) is bool or subtotal_cents < 0:
        raise ValueError("subtotal")
    if type(member) is not bool:
        raise ValueError("member")
    if coupon is not None and type(coupon) is not str:
        raise ValueError("coupon type")
    if coupon not in (None, "SAVE10", "LESS500"):
        raise ValueError("coupon value")
    if subtotal_cents == 0:
        return 0
    percentage = 5 if member else 0
    if coupon == "SAVE10":
        percentage = 10
    discount = subtotal_cents * percentage // 100
    merchandise = subtotal_cents - discount
    if coupon == "LESS500":
        merchandise = max(0, merchandise - 500)
    shipping = 0 if merchandise >= 5000 else 599
    return merchandise + shipping
