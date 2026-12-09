import pathlib
import unittest

from gitpokemon import calendar

FIXTURE = pathlib.Path(__file__).parent / "fixtures" / "contributions.html"


class ParseTest(unittest.TestCase):
    def setUp(self):
        self.days = calendar.parse(FIXTURE.read_text(encoding="utf-8"))

    def test_reads_every_cell_in_date_order(self):
        self.assertEqual([d["date"] for d in self.days],
                         ["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-04"])

    def test_handles_both_attribute_orders(self):
        # the third cell has id before data-date
        self.assertEqual(self.days[2]["count"], 1204)

    def test_no_contributions_means_zero(self):
        self.assertEqual(self.days[1]["count"], 0)

    def test_weekday_is_sunday_first(self):
        # 2026-01-04 is a Sunday
        self.assertEqual(self.days[3]["weekday"], 0)
        # 2026-01-01 is a Thursday
        self.assertEqual(self.days[0]["weekday"], 4)

    def test_summary(self):
        s = calendar.summarise(self.days)
        self.assertEqual(s["total"], 1208)
        self.assertEqual(s["active"], 3)
        self.assertEqual(s["span"], 4)
        self.assertEqual(s["streak"], 2)        # Jan 3 and Jan 4
        self.assertEqual(s["best"]["date"], "2026-01-03")

    def test_empty_html_yields_nothing(self):
        self.assertEqual(calendar.parse("<html></html>"), [])


if __name__ == "__main__":
    unittest.main()
