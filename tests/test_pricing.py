import unittest

from src.pricing import calculate_total


class IntSubclass(int):
    pass


class StrSubclass(str):
    pass


class CalculateTotalTests(unittest.TestCase):
    def test_default_pricing_and_shipping_boundary(self):
        for subtotal, expected in ((1, 600), (4999, 5598), (5000, 5000), (5001, 5001)):
            with self.subTest(subtotal=subtotal):
                self.assertEqual(calculate_total(subtotal), expected)

    def test_member_discount_rounds_discount_down(self):
        for subtotal, expected in ((1, 600), (19, 618), (20, 618), (101, 695), (1000, 1549)):
            with self.subTest(subtotal=subtotal):
                self.assertEqual(calculate_total(subtotal, member=True), expected)

    def test_save10_overrides_member_discount(self):
        for member in (False, True):
            for subtotal, expected in ((1, 600), (9, 608), (10, 608), (101, 690), (10000, 9000)):
                with self.subTest(member=member, subtotal=subtotal):
                    self.assertEqual(calculate_total(subtotal, member, "SAVE10"), expected)

    def test_less500_after_member_discount_and_zero_floor(self):
        cases = (
            (1, False, 599),
            (499, False, 599),
            (500, False, 599),
            (501, False, 600),
            (526, True, 599),
            (527, True, 600),
            (1000, False, 1099),
            (1000, True, 1049),
            (10000, True, 9000),
        )
        for subtotal, member, expected in cases:
            with self.subTest(subtotal=subtotal, member=member):
                self.assertEqual(calculate_total(subtotal, member, "LESS500"), expected)

    def test_shipping_uses_discounted_merchandise(self):
        cases = (
            (5262, True, None, 5598),
            (5263, True, None, 5000),
            (5554, False, "SAVE10", 5598),
            (5555, False, "SAVE10", 5000),
            (5499, False, "LESS500", 5598),
            (5500, False, "LESS500", 5000),
            (5788, True, "LESS500", 5598),
            (5789, True, "LESS500", 5000),
        )
        for subtotal, member, coupon, expected in cases:
            with self.subTest(subtotal=subtotal, member=member, coupon=coupon):
                self.assertEqual(calculate_total(subtotal, member, coupon), expected)

    def test_zero_subtotal_with_all_valid_options(self):
        for member in (False, True):
            for coupon in (None, "SAVE10", "LESS500"):
                with self.subTest(member=member, coupon=coupon):
                    self.assertEqual(calculate_total(0, member, coupon), 0)

    def test_rejects_invalid_subtotals(self):
        for subtotal in (-1, -10000, True, False, 1.0, 0.0, "100", None, [], {}, IntSubclass(100)):
            with self.subTest(subtotal=subtotal):
                with self.assertRaises(ValueError):
                    calculate_total(subtotal)

    def test_rejects_invalid_members_even_for_zero_subtotal(self):
        for subtotal in (0, 1000):
            for member in (0, 1, None, "True", [], 1.0, IntSubclass(1)):
                with self.subTest(subtotal=subtotal, member=member):
                    with self.assertRaises(ValueError):
                        calculate_total(subtotal, member)

    def test_rejects_invalid_coupon_types_even_for_zero_subtotal(self):
        for subtotal in (0, 1000):
            for coupon in (True, False, 0, 500, 1.0, [], {}, b"SAVE10", StrSubclass("SAVE10")):
                with self.subTest(subtotal=subtotal, coupon=coupon):
                    with self.assertRaises(ValueError):
                        calculate_total(subtotal, coupon=coupon)

    def test_rejects_unknown_coupons_even_for_zero_subtotal(self):
        for subtotal in (0, 1000):
            for coupon in ("", "save10", "Save10", "less500", "LESS500 ", " SAVE10", "OTHER"):
                with self.subTest(subtotal=subtotal, coupon=coupon):
                    with self.assertRaises(ValueError):
                        calculate_total(subtotal, coupon=coupon)

    def test_large_integers_preserve_exact_arithmetic_and_return_type(self):
        cases = (
            (10**30 + 19, True, None, 950000000000000000000000000019),
            (10**30 + 19, True, "SAVE10", 900000000000000000000000000018),
            (10**30 + 19, True, "LESS500", 949999999999999999999999999519),
            (0, False, None, 0),
            (1, False, "LESS500", 599),
        )
        for subtotal, member, coupon, expected in cases:
            with self.subTest(subtotal=subtotal, member=member, coupon=coupon):
                result = calculate_total(subtotal, member, coupon)
                self.assertEqual(result, expected)
                self.assertIs(type(result), int)


if __name__ == "__main__":
    unittest.main()
