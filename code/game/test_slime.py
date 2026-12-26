import random
import unittest

import slime as sl

FAR = (50, 50)
ALWAYS_FREE = lambda cell: True  # noqa: E731


def run(slime, seconds, hero=FAR, is_free=ALWAYS_FREE, step=0.05):
    hits = 0
    for _ in range(round(seconds / step)):
        hits += bool(slime.update(step, hero, is_free))
    return hits


class SlimeTest(unittest.TestCase):
    def test_waits_3_to_5_seconds_then_moves_exactly_one_cell(self):
        for seed in range(20):
            slime = sl.Slime((10, 10), random.Random(seed))
            self.assertGreaterEqual(slime.wait, 3.0)
            self.assertLessEqual(slime.wait, 5.0)
            run(slime, slime.wait - 0.1)
            self.assertEqual(slime.cell, (10, 10))
            run(slime, 0.2 + sl.MOVE_SECONDS + 0.1)
            distance = abs(slime.cell[0] - 10) + abs(slime.cell[1] - 10)
            self.assertEqual(distance, 1)

    def test_does_not_leave_the_wander_area_or_enter_blocked_cells(self):
        slime = sl.Slime((10, 10), random.Random(1))
        blocked = {(11, 10)}
        for _ in range(400):
            run(slime, 5.0, is_free=lambda c: c not in blocked)
            self.assertNotIn(slime.cell, blocked)
            self.assertLessEqual(max(abs(slime.cell[0] - 10), abs(slime.cell[1] - 10)), sl.WANDER_RADIUS)

    def test_attacks_when_hero_is_in_any_of_the_8_neighbor_cells(self):
        for dc in (-1, 0, 1):
            for dr in (-1, 0, 1):
                slime = sl.Slime((10, 10), random.Random(0))
                self.assertGreaterEqual(run(slime, 1.5, hero=(10 + dc, 10 + dr)), 1, (dc, dr))

    def test_does_not_attack_two_cells_away(self):
        slime = sl.Slime((10, 10), random.Random(0))
        slime.wait = 100
        self.assertEqual(run(slime, 3.0, hero=(12, 10)), 0)
        self.assertEqual(slime.state, sl.IDLE)

    def test_hero_can_dodge_during_windup(self):
        slime = sl.Slime((10, 10), random.Random(0))
        slime.wait = 100
        slime.update(0.01, (11, 10), ALWAYS_FREE)
        self.assertEqual(slime.state, sl.WINDUP)
        self.assertEqual(run(slime, 1.5, hero=(14, 10)), 0)

    def test_does_not_chase_a_fleeing_hero(self):
        slime = sl.Slime((10, 10), random.Random(3))
        slime.wait = 100
        run(slime, 1.5, hero=(11, 10))
        run(slime, 3.0, hero=(20, 10))
        self.assertEqual(slime.cell, (10, 10))

    def test_defeated_slime_returns_to_home_after_10_seconds(self):
        slime = sl.Slime((10, 10), random.Random(0))
        slime.wait = 1
        slime.defeat()
        self.assertFalse(slime.alive)
        run(slime, 9.5)
        self.assertFalse(slime.alive)
        run(slime, 1.0)
        self.assertTrue(slime.alive)
        self.assertEqual(slime.cell, (10, 10))

    def test_spawn_skips_blocked_and_excluded_cells(self):
        free = lambda c: c[0] % 2 == 0  # noqa: E731
        slimes = sl.spawn_slimes(30, 20, 20, free, {(0, 0), (2, 2)}, random.Random(0))
        self.assertEqual(len(slimes), 30)
        self.assertEqual(len({s.cell for s in slimes}), 30)
        self.assertTrue(all(free(s.cell) and s.cell not in {(0, 0), (2, 2)} for s in slimes))


if __name__ == "__main__":
    unittest.main()
