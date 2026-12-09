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


class AnimationTest(unittest.TestCase):
    def setUp(self):
        self.stages = species.PRESETS["charmander"]
        self.marks = [0, 1300, 4000]
        self.pngs = [PNG] * 3

    def draw(self, stage, **kw):
        return render.plate(render.THEMES["dark"], self.stages, self.pngs,
                            stage, self.marks, 2000, **kw)

    def test_one_form_does_not_animate(self):
        self.assertNotIn("<animate", self.draw(0))

    def test_two_forms_animate(self):
        out = self.draw(1)
        self.assertIn("<animate", out)
        xml.dom.minidom.parseString(out)

    def test_animation_can_be_turned_off(self):
        self.assertNotIn("<animate", self.draw(2, animate=False))

    def test_each_reached_form_gets_a_track_plus_the_flash(self):
        self.assertEqual(self.draw(2).count("<animate"), 4)

    def test_sprites_are_embedded_once_each(self):
        out = self.draw(2)
        self.assertEqual(out.count("data:image/png;base64,"), 3)
        self.assertEqual(out.count("<symbol"), 3)

    def test_keytimes_run_from_zero_to_one_without_going_back(self):
        out = self.draw(2)
        for times in re.findall(r'keyTimes="([^"]+)"', out):
            values = [float(v) for v in times.split(";")]
            self.assertAlmostEqual(values[0], 0.0)
            self.assertAlmostEqual(values[-1], 1.0)
            self.assertEqual(values, sorted(values), times)

    def test_every_track_has_as_many_values_as_times(self):
        out = self.draw(2)
        pairs = re.findall(r'values="([^"]+)" keyTimes="([^"]+)"', out)
        self.assertTrue(pairs)
        for values, times in pairs:
            self.assertEqual(len(values.split(";")), len(times.split(";")))

    def test_timeline_grows_with_the_number_of_forms(self):
        self.assertLess(render.timeline(2)[0], render.timeline(4)[0])
        total, marks = render.timeline(3)
        self.assertEqual(marks[0], 0)
        self.assertEqual(marks[-1], total)


class LineStripTest(unittest.TestCase):
    def test_the_current_form_is_always_in_the_strip(self):
        stages = [{"id": i, "name": f"S{i}", "types": "X"} for i in range(6)]
        pngs = [PNG] * 6
        for stage in range(6):
            out = render.plate(render.THEMES["paper"], stages, pngs, stage,
                               list(range(0, 600, 100)), 550)
            shown = re.findall(r'href="#f(\d+)" x="\d+" y="98"', out)
            self.assertIn(str(stage), shown, f"stage {stage} missing from {shown}")

    def test_label_is_used(self):
        out = render.plate(render.THEMES["dark"], species.PRESETS["charmander"],
                           [PNG] * 3, 1, [0, 10, 20], 15, label="AWAKENING")
        self.assertIn("AWAKENING", out)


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
