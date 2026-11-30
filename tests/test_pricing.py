import unittest

from src.pricing import calculate_total


class IntSubclass(int):
    pass


class StringSubclass(str):
    pass


class PricingTests(unittest.TestCase):
    def assert_cases(self, cases):
        for subtotal, member, coupon, expected in cases:
            with self.subTest(subtotal=subtotal, member=member, coupon=coupon):
                actual = calculate_total(subtotal, member, coupon)
                self.assertIs(type(actual), int)
                self.assertEqual(actual, expected)

    def test_defaults_and_keyword_arguments(self):
        self.assertEqual(calculate_total(1000), 1599)
        self.assertEqual(calculate_total(subtotal_cents=1000, coupon="SAVE10", member=True), 1499)

    def test_regular_orders_and_shipping_boundary(self):
        self.assert_cases([
            (1, False, None, 600),
            (1000, False, None, 1599),
            (4999, False, None, 5598),
            (5000, False, None, 5000),
            (5001, False, None, 5001),
            (10000, False, None, 10000),
        ])

    def test_member_discount_and_shipping_boundary(self):
        self.assert_cases([
            (1000, True, None, 1549),
            (5000, True, None, 5349),
            (5262, True, None, 5598),
            (5263, True, None, 5000),
            (5264, True, None, 5001),
            (10000, True, None, 9500),
        ])

    def test_save10_is_larger_than_member_discount_and_does_not_stack(self):
        for member in (False, True):
            self.assert_cases([
                (1000, member, "SAVE10", 1499),
                (5000, member, "SAVE10", 5099),
                (5554, member, "SAVE10", 5598),
                (5555, member, "SAVE10", 5000),
                (5556, member, "SAVE10", 5001),
                (10000, member, "SAVE10", 9000),
            ])

    def test_fixed_coupon_after_member_discount(self):
        self.assert_cases([
            (1000, False, "LESS500", 1099),
            (1000, True, "LESS500", 1049),
            (10000, False, "LESS500", 9500),
            (10000, True, "LESS500", 9000),
            (5499, False, "LESS500", 5598),
            (5500, False, "LESS500", 5000),
            (5501, False, "LESS500", 5001),
            (5788, True, "LESS500", 5598),
            (5789, True, "LESS500", 5000),
            (5790, True, "LESS500", 5001),
        ])

    def test_fixed_coupon_clamps_merchandise_but_keeps_shipping(self):
        self.assert_cases([
            (1, False, "LESS500", 599),
            (499, False, "LESS500", 599),
            (500, False, "LESS500", 599),
            (501, False, "LESS500", 600),
            (1, True, "LESS500", 599),
            (500, True, "LESS500", 599),
            (526, True, "LESS500", 599),
            (527, True, "LESS500", 600),
        ])

    def test_discount_rounding_floors_discount_not_merchandise(self):
        self.assert_cases([
            (1, True, None, 600),
            (19, True, None, 618),
            (20, True, None, 618),
            (21, True, None, 619),
            (99, True, None, 694),
            (101, True, None, 695),
            (9, False, "SAVE10", 608),
            (10, False, "SAVE10", 608),
            (11, False, "SAVE10", 609),
            (99, False, "SAVE10", 689),
            (101, True, "SAVE10", 690),
            (1009, True, "LESS500", 1058),
        ])

    def test_zero_subtotal_for_every_valid_option(self):
        for member in (False, True):
            for coupon in (None, "SAVE10", "LESS500"):
                self.assert_cases([(0, member, coupon, 0)])

    def test_large_integers_remain_exact(self):
        self.assert_cases([
            (10**30 + 1, False, None, 10**30 + 1),
            (10**30 + 19, True, None, 95 * 10**28 + 19),
            (10**30 + 9, True, "SAVE10", 9 * 10**29 + 9),
            (10**30 + 19, True, "LESS500", 95 * 10**28 - 481),
        ])

    def test_invalid_subtotals(self):
        for subtotal in (-1, -10000, True, False, 0.0, 1000.0, "1000", None,
                         [], {}, complex(1, 0), IntSubclass(0), IntSubclass(1000)):
            with self.subTest(subtotal=repr(subtotal), type=type(subtotal)):
                with self.assertRaises(ValueError):
                    calculate_total(subtotal)

    def test_invalid_members_even_with_zero_subtotal(self):
        for subtotal in (0, 1000):
            for member in (None, 0, 1, -1, 0.0, 1.0, "True", "", [], {}, IntSubclass(1)):
                with self.subTest(subtotal=subtotal, member=repr(member)):
                    with self.assertRaises(ValueError):
                        calculate_total(subtotal, member=member)

    def test_invalid_coupon_types_even_with_zero_subtotal(self):
        for subtotal in (0, 1000):
            for coupon in (False, True, 0, 500, 10.0, b"SAVE10", [], {},
                           StringSubclass("SAVE10"), StringSubclass("LESS500")):
                with self.subTest(subtotal=subtotal, coupon=repr(coupon)):
                    with self.assertRaises(ValueError):
                        calculate_total(subtotal, coupon=coupon)

    def test_coupon_names_are_exact_even_with_zero_subtotal(self):
        for subtotal in (0, 1000):
            for coupon in ("", "save10", "Save10", "less500", "Less500", "SAVE20",
                           " SAVE10", "SAVE10 ", "LESS500\n", "SAVE10LESS500", "NONE"):
                with self.subTest(subtotal=subtotal, coupon=coupon):
                    with self.assertRaises(ValueError):
                        calculate_total(subtotal, coupon=coupon)


if __name__ == "__main__":
    unittest.main()
