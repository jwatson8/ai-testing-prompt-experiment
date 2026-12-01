import unittest

from src.pricing import calculate_total


class IntSubclass(int):
    pass


class StrSubclass(str):
    pass


class PricingTests(unittest.TestCase):
    def assert_total(self, expected, subtotal, member=False, coupon=None):
        actual = calculate_total(subtotal, member=member, coupon=coupon)
        self.assertIs(type(actual), int)
        self.assertEqual(expected, actual)

    def test_defaults_and_plain_shipping_boundary(self):
        for subtotal, expected in [(0, 0), (1, 600), (1000, 1599),
                                   (4999, 5598), (5000, 5000), (5001, 5001)]:
            with self.subTest(subtotal=subtotal):
                self.assert_total(expected, subtotal)

    def test_all_discount_combinations(self):
        # On 2000 cents, member saves 100, SAVE10 saves 200, and LESS500
        # follows the member discount. All these orders pay 599 shipping.
        cases = [(False, None, 2599), (True, None, 2499),
                 (False, "SAVE10", 2399), (True, "SAVE10", 2399),
                 (False, "LESS500", 2099), (True, "LESS500", 1999)]
        for member, coupon, expected in cases:
            with self.subTest(member=member, coupon=coupon):
                self.assert_total(expected, 2000, member, coupon)

    def test_zero_subtotal_with_every_valid_option(self):
        for member in (False, True):
            for coupon in (None, "SAVE10", "LESS500"):
                with self.subTest(member=member, coupon=coupon):
                    self.assert_total(0, 0, member, coupon)

    def test_shipping_uses_discounted_merchandise(self):
        cases = [(5000, True, None, 5349),
                 (5262, True, None, 5598), (5263, True, None, 5000),
                 (5554, False, "SAVE10", 5598),
                 (5555, False, "SAVE10", 5000),
                 (5555, True, "SAVE10", 5000),
                 (5499, False, "LESS500", 5598),
                 (5500, False, "LESS500", 5000),
                 (5788, True, "LESS500", 5598),
                 (5789, True, "LESS500", 5000)]
        for subtotal, member, coupon, expected in cases:
            with self.subTest(subtotal=subtotal, member=member, coupon=coupon):
                self.assert_total(expected, subtotal, member, coupon)

    def test_fixed_discount_floor_and_positive_orders_still_pay_shipping(self):
        cases = [(1, False, 599), (499, False, 599), (500, False, 599),
                 (501, False, 600), (500, True, 599), (526, True, 599),
                 (527, True, 600)]
        for subtotal, member, expected in cases:
            with self.subTest(subtotal=subtotal, member=member):
                self.assert_total(expected, subtotal, member, "LESS500")

    def test_percentage_discount_rounds_down(self):
        cases = [(19, True, None, 618), (20, True, None, 618),
                 (21, True, None, 619), (101, True, None, 695),
                 (9, False, "SAVE10", 608), (10, False, "SAVE10", 608),
                 (11, False, "SAVE10", 609), (101, False, "SAVE10", 690),
                 (101, True, "SAVE10", 690)]
        for subtotal, member, coupon, expected in cases:
            with self.subTest(subtotal=subtotal, member=member, coupon=coupon):
                self.assert_total(expected, subtotal, member, coupon)

    def test_large_amounts_keep_exact_integer_precision(self):
        subtotal = 1_000_000_000_000_000_019
        self.assert_total(subtotal, subtotal)
        self.assert_total(950_000_000_000_000_019, subtotal, True)
        self.assert_total(900_000_000_000_000_018, subtotal, True, "SAVE10")
        self.assert_total(950_000_000_000_000_019 - 500,
                          subtotal, True, "LESS500")

    def test_invalid_subtotals(self):
        invalid = [-1, -100, True, False, 0.0, 12.5, "100", None,
                   [], {}, object(), IntSubclass(100)]
        for subtotal in invalid:
            with self.subTest(subtotal=subtotal):
                with self.assertRaises(ValueError):
                    calculate_total(subtotal)

    def test_invalid_members_even_for_zero_subtotal(self):
        invalid = [None, 0, 1, -1, 0.0, "False", "", [], {}, object()]
        for subtotal in (0, 1000):
            for member in invalid:
                with self.subTest(subtotal=subtotal, member=member):
                    with self.assertRaises(ValueError):
                        calculate_total(subtotal, member=member)

    def test_invalid_coupon_types_even_for_zero_subtotal(self):
        invalid = [False, True, 0, 500, 1.0, [], {}, object(),
                   StrSubclass("SAVE10"), StrSubclass("LESS500")]
        for subtotal in (0, 1000):
            for coupon in invalid:
                with self.subTest(subtotal=subtotal, coupon=coupon):
                    with self.assertRaises(ValueError):
                        calculate_total(subtotal, coupon=coupon)

    def test_coupon_strings_must_match_exactly_even_for_zero_subtotal(self):
        invalid = ["", "save10", "Save10", "less500", "Less500", "SAVE20",
                   " SAVE10", "SAVE10 ", "LESS500\n", "NONE"]
        for subtotal in (0, 1000):
            for coupon in invalid:
                with self.subTest(subtotal=subtotal, coupon=coupon):
                    with self.assertRaises(ValueError):
                        calculate_total(subtotal, coupon=coupon)


if __name__ == "__main__":
    unittest.main()
