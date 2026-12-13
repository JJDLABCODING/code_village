import unittest

import autotile


class AutotileTest(unittest.TestCase):
    def test_isolated_cell_has_mask_zero(self):
        self.assertEqual(autotile.neighbor_mask({(3, 3)}, 3, 3), 0)

    def test_each_direction_sets_its_own_bit(self):
        cells = {(3, 3), (3, 2), (4, 3), (3, 4), (2, 3)}
        self.assertEqual(autotile.neighbor_mask({(3, 3), (3, 2)}, 3, 3), autotile.NORTH)
        self.assertEqual(autotile.neighbor_mask({(3, 3), (4, 3)}, 3, 3), autotile.EAST)
        self.assertEqual(autotile.neighbor_mask({(3, 3), (3, 4)}, 3, 3), autotile.SOUTH)
        self.assertEqual(autotile.neighbor_mask({(3, 3), (2, 3)}, 3, 3), autotile.WEST)
        self.assertEqual(autotile.neighbor_mask(cells, 3, 3), 15)

    def test_diagonal_neighbors_are_ignored(self):
        self.assertEqual(autotile.neighbor_mask({(3, 3), (4, 4), (2, 2)}, 3, 3), 0)

    def test_horizontal_road_ends_and_middle(self):
        road = {(0, 0), (1, 0), (2, 0)}
        self.assertEqual(autotile.neighbor_mask(road, 0, 0), autotile.EAST)
        self.assertEqual(autotile.neighbor_mask(road, 1, 0), autotile.EAST | autotile.WEST)
        self.assertEqual(autotile.neighbor_mask(road, 2, 0), autotile.WEST)

    def test_tile_name_uses_two_digit_mask(self):
        self.assertEqual(autotile.autotile_name("road", 3), "road_03.png")
        self.assertEqual(autotile.autotile_name("river", 15), "river_15.png")


if __name__ == "__main__":
    unittest.main()
