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
        name, stages = species.load("auto", "dachanh")
        self.assertIn(name, species.PRESETS)
        self.assertEqual(stages, species.PRESETS[name])

    def test_named_line(self):
        name, stages = species.load("Charmander", "whoever")
        self.assertEqual(name, "charmander")
        self.assertEqual(stages[2]["name"], "Charizard")

    def test_unknown_line_is_rejected(self):
        with self.assertRaises(SystemExit):
            species.load("mewtwo", "whoever")

    def test_custom_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "line.json"
            p.write_text(json.dumps([{"id": "a", "name": "A", "types": "X"},
                                     {"id": "b", "name": "B", "types": "X"}]))
            name, stages = species.load("custom", "whoever", str(p))
            self.assertEqual(len(stages), 2)

    def test_custom_file_must_have_the_right_shape(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "line.json"
            p.write_text(json.dumps([{"id": "a", "name": "A"}]))
            with self.assertRaises(SystemExit):
                species.load("custom", "whoever", str(p))


class ThresholdTest(unittest.TestCase):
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
