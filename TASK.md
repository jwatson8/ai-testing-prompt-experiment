Implement a Python order-pricing function and add automated unittest tests.

Public interface:
    calculate_total(subtotal_cents, member=False, coupon=None) -> int

Create the implementation in src/pricing.py and tests in tests/.

Requirements:
1. subtotal_cents must be a nonnegative built-in int; bool is invalid.
   Raise ValueError for an invalid subtotal.
2. member must be a built-in bool. Otherwise raise ValueError.
3. coupon must be None or a built-in str. Otherwise raise ValueError.
4. Accepted coupon strings are exactly "SAVE10" and "LESS500".
   Other strings, including different capitalization, raise ValueError.
5. Members receive a 5% merchandise discount.
6. SAVE10 provides a 10% merchandise discount. It does not stack with
   the member discount: apply the larger percentage.
7. Calculate the percentage discount using integer arithmetic:
   discount_cents = subtotal_cents * percentage // 100.
   Subtract that discount from the subtotal.
8. LESS500 subtracts 500 cents after any member discount. The
   merchandise amount cannot fall below zero.
9. Shipping costs 599 cents unless the discounted merchandise amount
   is at least 5000 cents, in which case shipping is free.
10. A zero subtotal returns zero, but all arguments must still be validated.
    A positive subtotal reduced to zero still incurs shipping.
11. Return the discounted merchandise amount plus shipping as an int.
    Do not add tax, perform I/O, or modify external state.

Implement the feature, add tests, and run them.

