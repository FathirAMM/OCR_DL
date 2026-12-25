import unittest

from dl_parser import parse_licence_text, tesseract_config

SAMPLE = """democratic socialist republic of sri lanka
driving licence
1,2. perera mudiyanselage kamal
3. 12.05.1985
4a. 01.02.2020 4b. 01.02.2028
4d. 851234567v
5. b1234567
8. 123/4 temple road, colombo 05
"""


class ParserTests(unittest.TestCase):
    def test_sample_licence(self):
        f = parse_licence_text(SAMPLE)
        self.assertEqual(f["name"], "PERERA MUDIYANSELAGE KAMAL")
        self.assertEqual(f["dob"], "12.05.1985")
        self.assertEqual(f["nic"], "851234567V")
        self.assertEqual(f["dl_id"], "B1234567")
        self.assertEqual(f["address"], "123/4 TEMPLE ROAD, COLOMBO 05")

    def test_address_not_taken_from_birth_year(self):
        # the old pattern r'8(.+)' grabbed '5' from '1985' as the address
        f = parse_licence_text("3. 12.05.1985\n")
        self.assertIsNone(f["address"])

    def test_new_12_digit_nic_and_spacing(self):
        f = parse_licence_text("4d. 198512345678\n5. B 7654321\n3. 01/02/1990")
        self.assertEqual(f["nic"], "198512345678")
        self.assertEqual(f["dl_id"], "B7654321")
        self.assertEqual(f["dob"], "01.02.1990")

    def test_empty(self):
        self.assertTrue(all(v is None for v in parse_licence_text("").values()))


class ConfigTests(unittest.TestCase):
    def test_only_installed_languages(self):
        self.assertEqual(tesseract_config({"eng", "sin", "osd"}), "-l eng+sin --oem 1 --psm 3")
        self.assertEqual(tesseract_config(set()), "-l eng --oem 1 --psm 3")


if __name__ == "__main__":
    unittest.main()
