import unittest

from gitpokemon import shiny


class ShinyTest(unittest.TestCase):
    def test_is_deterministic(self):
        a = shiny.is_shiny(31809855, 374, 3718)
        b = shiny.is_shiny(31809855, 374, 3718)
        self.assertEqual(a, b)

    def test_once_found_it_stays_found(self):
        found_at = None
        for total in range(0, 400_000, 1000):
            if shiny.is_shiny(1, 1, total):
                found_at = total
                break
        self.assertIsNotNone(found_at, "a shiny should turn up eventually")
        for total in range(found_at, found_at + 50_000, 1000):
            self.assertTrue(shiny.is_shiny(1, 1, total))

    def test_different_people_get_different_answers(self):
        got = [shiny.is_shiny(i, 25, 50_000) for i in range(40)]
        self.assertIn(True, got)
        self.assertIn(False, got)

    def test_odds_of_one_always_shines(self):
        self.assertTrue(shiny.is_shiny(5, 5, 0, odds=1))

    def test_rolls_grow_with_contributions(self):
        self.assertEqual(shiny.rolls(0), 1)
        self.assertEqual(shiny.rolls(10), 2)
        self.assertEqual(shiny.rolls(3718), 372)

    def test_chance_rises_and_stays_a_probability(self):
        a, b = shiny.chance(100), shiny.chance(10_000)
        self.assertLess(a, b)
        self.assertTrue(0.0 < a < b < 1.0)


if __name__ == "__main__":
    unittest.main()
