import unittest

import world_grid as grid


class WorldGridTest(unittest.TestCase):
    def test_map_is_100_by_100_cells_of_50_pixels(self):
        self.assertEqual((grid.MAP_COLUMNS, grid.MAP_ROWS), (100, 100))
        self.assertEqual((grid.MAP_WIDTH, grid.MAP_HEIGHT), (5000, 5000))

    def test_view_shows_9_cells_across_and_down(self):
        self.assertEqual((grid.VIEW_WIDTH, grid.VIEW_HEIGHT), (450, 450))
        self.assertEqual(grid.visible_cell_range(0, 0), (0, 9, 0, 9))

    def test_camera_cannot_leave_the_map(self):
        self.assertEqual(grid.clamp_camera(-30, -5), (0, 0))
        self.assertEqual(grid.clamp_camera(9999, 9999), (4550, 4550))

    def test_view_at_map_end_stays_inside_100_cells(self):
        self.assertEqual(grid.visible_cell_range(4550, 4550), (91, 100, 91, 100))

    def test_partial_scroll_shows_one_extra_column_and_row(self):
        self.assertEqual(grid.visible_cell_range(25, 25), (0, 10, 0, 10))

    def test_grid_lines_are_every_50_pixels_on_screen(self):
        vertical, horizontal = grid.grid_lines(0, 0)
        self.assertEqual(vertical, [0, 50, 100, 150, 200, 250, 300, 350, 400, 450])
        self.assertEqual(horizontal, vertical)
        vertical, _ = grid.grid_lines(25, 0)
        self.assertEqual(vertical[:3], [-25, 25, 75])


if __name__ == "__main__":
    unittest.main()
