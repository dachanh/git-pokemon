import json
import pathlib
import tempfile
import unittest

from gitpokemon import species


class PresetTest(unittest.TestCase):
    def test_every_preset_is_well_formed(self):
        for name, stages in species.PRESETS.items():
            with self.subTest(line=name):
                self.assertGreaterEqual(len(stages), 2)
                self.assertEqual(stages[0]["name"].lower(), name)
                for s in stages:
                    self.assertEqual({"id", "name", "types"}, set(s))
                    self.assertIsInstance(s["id"], int)
                    self.assertTrue(s["name"] and s["types"])

    def test_no_duplicate_sprite_ids_within_a_line(self):
        for name, stages in species.PRESETS.items():
            ids = [s["id"] for s in stages]
            self.assertEqual(len(ids), len(set(ids)), name)


class PickTest(unittest.TestCase):
    def test_is_deterministic_and_case_insensitive(self):
        self.assertEqual(species.pick("dachanh"), species.pick("DaChAnH"))
        self.assertEqual(species.pick("dachanh"), species.pick("dachanh"))

    def test_spreads_across_the_table(self):
        got = {species.pick(f"user{i}") for i in range(300)}
        self.assertGreater(len(got), len(species.PRESETS) // 2)

    def test_always_returns_a_known_line(self):
        for i in range(50):
            self.assertIn(species.pick(f"person-{i}"), species.PRESETS)


class LoadTest(unittest.TestCase):
    def test_auto_resolves(self):
        line = species.load("auto", "dachanh")
        self.assertIn(line["key"], species.PRESETS)
        self.assertEqual(line["stages"], species.PRESETS[line["key"]])

    def test_named_line(self):
        line = species.load("Charmander", "whoever")
        self.assertEqual(line["key"], "charmander")
        self.assertEqual(line["stages"][2]["name"], "Charizard")
        self.assertEqual(line["label"], "EVOLUTION LINE")

    def test_unknown_line_is_rejected(self):
        with self.assertRaises(SystemExit):
            species.load("missingno", "whoever")

    def test_custom_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "line.json"
            p.write_text(json.dumps([{"id": "a", "name": "A", "types": "X"},
                                     {"id": "b", "name": "B", "types": "X"}]))
            line = species.load("custom", "whoever", str(p))
            self.assertEqual(len(line["stages"]), 2)

    def test_custom_file_must_have_the_right_shape(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "line.json"
            p.write_text(json.dumps([{"id": "a", "name": "A"}]))
            with self.assertRaises(SystemExit):
                species.load("custom", "whoever", str(p))


class LegendTest(unittest.TestCase):
    def test_a_legend_hides_behind_a_disguise(self):
        line = species.load("mewtwo", "whoever")
        self.assertEqual(line["label"], "AWAKENING")
        self.assertEqual(line["stages"][0]["name"], "Ditto")
        self.assertEqual(line["stages"][1]["name"], "Mewtwo")

    def test_mythicals_are_rarer_than_legendaries(self):
        self.assertGreater(species.load("mew", "x")["top"],
                           species.load("mewtwo", "x")["top"])

    def test_auto_never_hands_out_a_legend(self):
        for i in range(400):
            self.assertNotIn(species.pick(f"person-{i}"), species.LEGENDS)

    def test_every_legend_is_well_formed(self):
        for key, (sid, name, types, rank) in species.LEGENDS.items():
            with self.subTest(legend=key):
                self.assertIsInstance(sid, int)
                self.assertTrue(name and types)
                self.assertIn(rank, ("legendary", "mythical"))


class FormTest(unittest.TestCase):
    def test_ascending_appends_one_stage(self):
        plain = species.load("charmander", "x")
        risen = species.load("charmander", "x", ascend=True)
        self.assertEqual(len(risen["stages"]), len(plain["stages"]) + 1)
        self.assertEqual(risen["label"], "ASCENSION")
        self.assertIn("Charizard Mega", risen["stages"][-1]["name"])

    def test_a_named_form_can_be_chosen(self):
        line = species.load("charmander", "x", ascend="mega y")
        self.assertEqual(line["stages"][-1]["name"], "Charizard Mega Y")

    def test_unknown_form_is_rejected(self):
        with self.assertRaises(SystemExit):
            species.load("charmander", "x", ascend="mega z")

    def test_a_line_without_forms_says_so(self):
        without = [k for k, v in species.PRESETS.items() if not species.forms_for(v)]
        self.assertTrue(without, "expected at least one line with no alternate form")
        with self.assertRaises(SystemExit):
            species.load(without[0], "x", ascend=True)

    def test_ascending_does_not_mutate_the_preset(self):
        before = len(species.PRESETS["charmander"])
        species.load("charmander", "x", ascend=True)
        self.assertEqual(len(species.PRESETS["charmander"]), before)

    def test_every_form_points_at_a_known_line(self):
        finals = {str(v[-1]["name"]).lower() for v in species.PRESETS.values()}
        for key in species.FORMS:
            self.assertIn(key, finals)


class ThresholdTest(unittest.TestCase):
    def test_top_is_respected(self):
        line = species.PRESETS["charmander"]
        self.assertEqual(species.thresholds(line, "", 9000)[-1], 9000)

    def test_default_curve_starts_at_zero_and_rises(self):
        for name, stages in species.PRESETS.items():
            marks = species.thresholds(stages)
            with self.subTest(line=name):
                self.assertEqual(len(marks), len(stages))
                self.assertEqual(marks[0], 0)
                self.assertTrue(all(b > a for a, b in zip(marks, marks[1:])))

    def test_explicit_list(self):
        line = species.PRESETS["charmander"]
        self.assertEqual(species.thresholds(line, "0 100 200"), [0, 100, 200])
        self.assertEqual(species.thresholds(line, "100, 200"), [0, 100, 200])

    def test_rejects_bad_input(self):
        line = species.PRESETS["charmander"]
        for bad in ("1 2 3", "0 200 100", "0 100", "0 100 100 200"):
            with self.subTest(spec=bad), self.assertRaises(SystemExit):
                species.thresholds(line, bad)

    def test_stage_for(self):
        marks = [0, 100, 200]
        self.assertEqual(species.stage_for(0, marks), 0)
        self.assertEqual(species.stage_for(99, marks), 0)
        self.assertEqual(species.stage_for(100, marks), 1)
        self.assertEqual(species.stage_for(10_000, marks), 2)


if __name__ == "__main__":
    unittest.main()
