import unittest

from arabic_phone import clean, format_national, is_valid, normalize, parse


class TestCleaning(unittest.TestCase):
    def test_arabic_digits(self):
        self.assertEqual(clean("٠١٠٠١٢٣٤٥٦٧"), "01001234567")

    def test_eastern_arabic_digits(self):
        self.assertEqual(clean("۰۱۰۰۱۲۳۴۵۶۷"), "01001234567")

    def test_spaces_and_dashes(self):
        self.assertEqual(clean("0100-123 4567"), "01001234567")

    def test_parentheses_and_plus(self):
        self.assertEqual(clean("(+20) 100 123 4567"), "+201001234567")

    def test_bidi_marks_removed(self):
        self.assertEqual(clean("\u200f01001234567\u200f"), "01001234567")


class TestEgyptMobile(unittest.TestCase):
    def test_vodafone(self):
        info = parse("0100 123 4567")
        self.assertTrue(info.valid)
        self.assertEqual(info.e164, "+201001234567")
        self.assertEqual(info.kind, "mobile")
        self.assertEqual(info.operator, "فودافون")
        self.assertEqual(info.national, "01001234567")

    def test_all_operators(self):
        cases = {"011": "إي آند (اتصالات سابقًا)", "012": "أورنج", "015": "وي"}
        for prefix, operator in cases.items():
            info = parse(f"{prefix}12345678")
            self.assertTrue(info.valid, prefix)
            self.assertEqual(info.operator, operator, prefix)

    def test_international_with_plus(self):
        self.assertEqual(parse("+20 100 123 4567").e164, "+201001234567")

    def test_international_with_00(self):
        self.assertEqual(parse("00201001234567").e164, "+201001234567")

    def test_international_without_plus(self):
        self.assertEqual(parse("201001234567").e164, "+201001234567")

    def test_wrong_length(self):
        info = parse("0100123456")
        self.assertFalse(info.valid)
        self.assertIn("11", info.reason)

    def test_unknown_prefix(self):
        info = parse("01991234567")
        self.assertFalse(info.valid)


class TestEgyptLandline(unittest.TestCase):
    def test_cairo(self):
        info = parse("0223456789")
        self.assertTrue(info.valid)
        self.assertEqual(info.kind, "landline")
        self.assertIn("القاهرة", info.area)

    def test_alexandria(self):
        info = parse("034567890")
        self.assertEqual(info.area, "الإسكندرية")

    def test_gharbia(self):
        info = parse("0403333333")
        self.assertEqual(info.area, "الغربية")

    def test_landline_length(self):
        self.assertFalse(parse("04012").valid)


class TestOtherCountries(unittest.TestCase):
    def test_saudi_stc(self):
        info = parse("0501234567", country="SA")
        self.assertTrue(info.valid)
        self.assertEqual(info.country, "SA")
        self.assertEqual(info.e164, "+966501234567")
        self.assertEqual(info.operator, "STC")

    def test_saudi_from_international(self):
        self.assertEqual(parse("+966 50 123 4567").country, "SA")

    def test_uae(self):
        info = parse("0501234567", country="AE")
        self.assertTrue(info.valid)
        self.assertEqual(info.e164, "+971501234567")

    def test_kuwait_no_trunk(self):
        info = parse("51234567", country="KW")
        self.assertTrue(info.valid)
        self.assertEqual(info.e164, "+96551234567")

    def test_unsupported_country(self):
        self.assertFalse(parse("0501234567", country="ZZ").valid)


class TestHelpers(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize("٠١٠٠ ١٢٣ ٤٥٦٧"), "+201001234567")

    def test_normalize_invalid_raises(self):
        with self.assertRaises(ValueError):
            normalize("كلام")

    def test_is_valid(self):
        self.assertTrue(is_valid("01001234567"))
        self.assertFalse(is_valid(""))

    def test_format_national(self):
        self.assertEqual(format_national("+201001234567"), "010 0123 4567")

    def test_empty(self):
        self.assertFalse(parse("").valid)


if __name__ == "__main__":
    unittest.main(verbosity=2)
