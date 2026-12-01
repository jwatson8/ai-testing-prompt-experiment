import unittest

from src.pricing import calculate_total


class IntSubclass(int):
    pass


class StrSubclass(str):
    pass


class PricingTests(unittest.TestCase):
    def test_defaults_and_plain_shipping_threshold(self):
        for subtotal, expected in ((1, 600), (4999, 5598), (5000, 5000), (5001, 5001)):
            with self.subTest(subtotal=subtotal):
                self.assertEqual(calculate_total(subtotal), expected)

    def test_discount_combinations(self):
        cases = (
            (False, None, 10000),
            (True, None, 9500),
            (False, "SAVE10", 9000),
            (True, "SAVE10", 9000),
            (False, "LESS500", 9500),
            (True, "LESS500", 9000),
        )
        for member, coupon, expected in cases:
            with self.subTest(member=member, coupon=coupon):
                self.assertEqual(calculate_total(10000, member, coupon), expected)

    def test_percentage_discount_rounds_down_before_subtraction(self):
        cases = (
            (19, True, None, 618),
            (20, True, None, 618),
            (101, True, None, 695),
            (9, False, "SAVE10", 608),
            (10, False, "SAVE10", 608),
            (109, True, "SAVE10", 698),
            (1001, True, "LESS500", 1050),
        )
        for subtotal, member, coupon, expected in cases:
            with self.subTest(subtotal=subtotal, member=member, coupon=coupon):
                self.assertEqual(calculate_total(subtotal, member, coupon), expected)

    def test_shipping_uses_merchandise_after_all_discounts(self):
        cases = (
            (5262, True, None, 5598),
            (5263, True, None, 5000),
            (5554, False, "SAVE10", 5598),
            (5555, False, "SAVE10", 5000),
            (5554, True, "SAVE10", 5598),
            (5555, True, "SAVE10", 5000),
            (5499, False, "LESS500", 5598),
            (5500, False, "LESS500", 5000),
            (5788, True, "LESS500", 5598),
            (5789, True, "LESS500", 5000),
        )
        for subtotal, member, coupon, expected in cases:
            with self.subTest(subtotal=subtotal, member=member, coupon=coupon):
                self.assertEqual(calculate_total(subtotal, member, coupon), expected)

    def test_zero_subtotal_with_every_valid_option(self):
        for member in (False, True):
            for coupon in (None, "SAVE10", "LESS500"):
                with self.subTest(member=member, coupon=coupon):
                    self.assertEqual(calculate_total(0, member, coupon), 0)

    def test_positive_subtotal_reduced_to_zero_still_has_shipping(self):
        for subtotal, member in ((1, False), (499, False), (500, False), (500, True), (526, True)):
            with self.subTest(subtotal=subtotal, member=member):
                self.assertEqual(calculate_total(subtotal, member, "LESS500"), 599)
        self.assertEqual(calculate_total(501, False, "LESS500"), 600)
        self.assertEqual(calculate_total(527, True, "LESS500"), 600)

    def test_invalid_subtotals(self):
        for subtotal in (-1, -10000, True, False, 0.0, 100.5, "100", None, [], {}, IntSubclass(100)):
            with self.subTest(subtotal=subtotal):
                with self.assertRaises(ValueError):
                    calculate_total(subtotal)

    def test_invalid_members_including_when_subtotal_zero(self):
        for subtotal in (0, 10000):
            for member in (0, 1, None, "True", [], {}, 1.0, IntSubclass(1)):
                with self.subTest(subtotal=subtotal, member=member):
                    with self.assertRaises(ValueError):
                        calculate_total(subtotal, member=member)

    def test_invalid_coupons_including_when_subtotal_zero(self):
        invalid = ("", "save10", "Save10", "less500", "SAVE10 ", " LESS500", "OTHER", 10, True, False, [], {}, b"SAVE10", StrSubclass("SAVE10"))
        for subtotal in (0, 10000):
            for coupon in invalid:
                with self.subTest(subtotal=subtotal, coupon=coupon):
                    with self.assertRaises(ValueError):
                        calculate_total(subtotal, coupon=coupon)

    def test_large_integer_arithmetic_and_return_type(self):
        subtotal = 10**100 + 19
        for member, coupon, percentage, fixed in ((False, None, 0, 0), (True, None, 5, 0), (True, "SAVE10", 10, 0), (True, "LESS500", 5, 500)):
            with self.subTest(member=member, coupon=coupon):
                total = calculate_total(subtotal, member, coupon)
                self.assertEqual(total, subtotal - subtotal * percentage // 100 - fixed)
                self.assertIs(type(total), int)
        self.assertIs(type(calculate_total(0)), int)
        self.assertIs(type(calculate_total(1)), int)


if __name__ == "__main__":
    unittest.main()
