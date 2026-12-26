import os
import random
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame  # noqa: E402

import slime as slime_rules  # noqa: E402
import village_demo as demo  # noqa: E402


class HeroCombatTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode(demo.WINDOW_SIZE)

    def setUp(self):
        self.hero = demo.Hero()
        self.center = self.hero.center()

    def look(self, dx, dy):
        self.hero.look_at(self.center[0] + dx, self.center[1] + dy)
        return self.hero.direction()

    def test_hero_faces_the_mouse_in_four_directions(self):
        self.assertEqual(self.look(100, 10), (1, 0))
        self.assertEqual(self.look(-100, 10), (-1, 0))
        self.assertEqual(self.look(10, 100), (0, 1))
        self.assertEqual(self.look(10, -100), (0, -1))

    def test_sword_hits_the_three_cells_in_front_only(self):
        self.look(100, 0)
        column, row = self.hero.cell()
        front = slime_rules.Slime((column + 1, row - 1), random.Random(0))
        side_front = slime_rules.Slime((column + 1, row), random.Random(0))
        behind = slime_rules.Slime((column - 1, row), random.Random(0))
        far = slime_rules.Slime((column + 2, row), random.Random(0))
        self.hero.attack([front, side_front, behind, far])
        self.assertEqual([front.alive, side_front.alive, behind.alive, far.alive], [False, False, True, True])

    def test_attack_has_a_cooldown_and_faces_up_correctly(self):
        self.look(0, -100)
        column, row = self.hero.cell()
        above = slime_rules.Slime((column, row - 1), random.Random(0))
        self.hero.attack([])
        self.hero.attack([above])  # 휘두르는 중에는 다시 공격하지 않는다
        self.assertTrue(above.alive)
        self.hero.update(pygame.key.get_pressed(), demo.HERO_ATTACK_SECONDS + 0.01)
        self.hero.attack([above])
        self.assertFalse(above.alive)

    def test_walking_does_not_change_where_the_hero_looks(self):
        self.look(100, 0)

        class Keys(dict):
            def __getitem__(self, key):
                return self.get(key, 0)

        self.hero.update(Keys({pygame.K_a: 1}), 0.05)
        self.assertEqual(self.hero.direction(), (1, 0))


if __name__ == "__main__":
    unittest.main()
