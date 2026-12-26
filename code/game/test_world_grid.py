import unittest

import world_grid as grid


class WorldGridTest(unittest.TestCase):
    def test_map_is_100_by_100_cells_of_50_pixels(self):
        self.assertEqual((grid.MAP_COLUMNS, grid.MAP_ROWS), (100, 100))
        self.assertEqual((grid.MAP_WIDTH, grid.MAP_HEIGHT), (5000, 5000))

    def test_view_shows_odd_number_of_cells(self):
        self.assertEqual((grid.VIEW_COLUMNS, grid.VIEW_ROWS), (11, 9))
        self.assertEqual((grid.VIEW_WIDTH, grid.VIEW_HEIGHT), (550, 450))
        self.assertEqual(grid.visible_cell_range(0, 0), (0, 11, 0, 9))

    def test_initial_camera_puts_map_center_cell_in_view_center(self):
        camera = grid.initial_camera()
        self.assertEqual(camera, (2250, 2300))
        self.assertEqual(grid.center_cell(*camera), (50, 50))
        self.assertEqual(grid.visible_cell_range(*camera), (45, 56, 46, 55))

    def test_camera_cannot_leave_the_map(self):
        self.assertEqual(grid.clamp_camera(-30, -5), (0, 0))
        self.assertEqual(grid.clamp_camera(9999, 9999), (4450, 4550))

    def test_view_at_map_end_stays_inside_100_cells(self):
        self.assertEqual(grid.visible_cell_range(4450, 4550), (89, 100, 91, 100))

    def test_partial_scroll_shows_one_extra_column_and_row(self):
        self.assertEqual(grid.visible_cell_range(25, 25), (0, 12, 0, 10))

    def test_grid_lines_are_every_50_pixels_on_screen(self):
        vertical, horizontal = grid.grid_lines(0, 0)
        self.assertEqual(vertical, list(range(0, 551, 50)))
        self.assertEqual(horizontal, list(range(0, 451, 50)))
        vertical, _ = grid.grid_lines(25, 0)
        self.assertEqual(vertical[:3], [-25, 25, 75])


    def test_rectangle_hits_only_the_blocked_cell_it_overlaps(self):
        blocked = {(2, 1)}
        self.assertTrue(grid.hits_blocked_cell(100, 50, 10, 10, blocked))
        self.assertTrue(grid.hits_blocked_cell(95, 45, 10, 10, blocked))
        self.assertFalse(grid.hits_blocked_cell(50, 50, 50, 50, blocked))  # 셀 (1, 1)에 딱 맞음


    def test_rectangle_hits_a_partial_cell_obstacle_only_where_it_is(self):
        rects = {(1, 1): [(70, 60, 16, 24)]}
        self.assertTrue(grid.hits_blocked_cell(80, 70, 10, 10, set(), rects))
        self.assertFalse(grid.hits_blocked_cell(50, 50, 10, 10, set(), rects))  # 같은 셀이어도 줄기 밖


if __name__ == "__main__":
    unittest.main()
