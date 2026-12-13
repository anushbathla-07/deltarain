import unittest
from extract_rainfall import parse_rainfall_block

class ParserTests(unittest.TestCase):
    def test_each_assigns_amount_to_every_station_in_group(self):
        text = "Attur (dist Salem) 9, Pozhichalur (dist Chengalpattu) 7 each"
        rows, warnings = parse_rainfall_block(text, "2026-12-03")
        self.assertEqual(rows, [])  # both are outside the four target districts
        self.assertEqual(warnings, [])

    def test_delta_each_group_and_single_amount(self):
        text = ("Vedaranyam (dist Nagapattinam), Muthupet (dist Thiruvarur) 5 each, "
                "Adiramapattinam (dist Thanjavur) 4")
        rows, warnings = parse_rainfall_block(text, "2026-12-03")
        got={(r['station'],r['district'],r['rain_mm']) for r in rows}
        self.assertEqual(got, {("Vedaranyam","Nagapattinam",50.0),
                               ("Muthupet","Tiruvarur",50.0),
                               ("Adiramapattinam","Thanjavur",40.0)})
        self.assertEqual(warnings, [])

if __name__ == '__main__': unittest.main()
