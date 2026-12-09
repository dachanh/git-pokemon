import re
import unittest
import xml.dom.minidom

from gitpokemon import render, species

PNG = (b"\x89PNG\r\n\x1a\n" + b"\x00" * 32)      # enough to base64, never decoded


class PlateTest(unittest.TestCase):
    def setUp(self):
        self.stages = species.PRESETS["magnemite"]
        self.marks = [0, 1500, 4000]
        self.pngs = [PNG] * len(self.stages)

    def draw(self, stage=1, total=3718, **kw):
        return render.plate(render.THEMES["dark"], self.stages, self.pngs,
                            stage, self.marks, total, **kw)

    def test_is_well_formed_xml(self):
        xml.dom.minidom.parseString(self.draw())

    def test_names_the_current_form(self):
        self.assertIn("MAGNETON", self.draw(stage=1))
        self.assertIn("MAGNEMITE", self.draw(stage=0, total=0))

    def test_counts_the_gap_to_the_next_form(self):
        self.assertIn("282 TO MAGNEZONE", self.draw(stage=1, total=3718))

    def test_last_stage_says_so_instead(self):
        out = self.draw(stage=2, total=9000)
        self.assertIn("FULLY EVOLVED", out)
        self.assertNotIn(" TO ", out.replace("FULLY EVOLVED", ""))

    def test_shiny_badge_appears_only_when_shiny(self):
        self.assertNotIn("SHINY", self.draw())
        self.assertIn("SHINY", self.draw(shiny=True))

    def test_sprites_are_embedded_not_linked(self):
        out = self.draw()
        self.assertIn("data:image/png;base64,", out)
        self.assertNotIn("http", out.split("</title>")[1])

    def test_escapes_text(self):
        stages = [{"id": "x", "name": "A & B", "types": "<odd>"},
                  {"id": "y", "name": "C", "types": "T"}]
        out = render.plate(render.THEMES["paper"], stages, [PNG, PNG], 0, [0, 10], 5)
        xml.dom.minidom.parseString(out)
        self.assertIn("A &amp; B", out)
        self.assertNotIn("<odd>", out)

    def test_progress_bar_never_overflows_its_track(self):
        for total in (0, 1500, 3999, 99_999):
            out = self.draw(stage=1, total=total)
            widths = [float(w) for w in re.findall(r'x="296" y="212" width="([\d.]+)"', out)]
            self.assertTrue(all(w <= 400 for w in widths), (total, widths))

    def test_a_two_stage_line_still_draws(self):
        stages = species.PRESETS["magikarp"]
        out = render.plate(render.THEMES["moss"], stages, [PNG, PNG], 0, [0, 4000], 10)
        xml.dom.minidom.parseString(out)


class ThemeTest(unittest.TestCase):
    def test_auto_writes_a_light_and_a_dark(self):
        got = [name for name, _ in render.themes_for("auto")]
        self.assertEqual(got, ["paper", "dark"])

    def test_single_theme(self):
        self.assertEqual([n for n, _ in render.themes_for("moss")], ["moss"])

    def test_unknown_theme_is_rejected(self):
        with self.assertRaises(SystemExit):
            render.themes_for("neon")

    def test_every_theme_defines_every_colour(self):
        keys = set(render.THEMES["paper"])
        for name, t in render.THEMES.items():
            self.assertEqual(set(t), keys, name)


if __name__ == "__main__":
    unittest.main()
