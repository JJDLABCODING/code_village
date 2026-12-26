import unittest
from pathlib import Path

import stage1_map as stage_map
from autotile import neighbor_mask

TILE_FOLDER = Path(__file__).resolve().parents[2] / "images" / "backgrounds"
STAGE = stage_map.build_stage1_map()
STANDING = [item for item in STAGE.objects if item.layer == stage_map.LAYER_STANDING]


class Stage1MapTest(unittest.TestCase):
    def test_map_has_100_by_100_cells(self):
        self.assertEqual((STAGE.columns, STAGE.rows), (100, 100))
        self.assertEqual(len(STAGE.base), 100)
        self.assertTrue(all(len(line) == 100 for line in STAGE.base))

    def test_same_seed_makes_same_map(self):
        again = stage_map.build_stage1_map()
        self.assertEqual(again.base, STAGE.base)
        self.assertEqual(again.objects, STAGE.objects)

    def test_every_image_used_by_the_map_exists(self):
        used = {image for line in STAGE.base for image in line} | {item.image for item in STAGE.objects}
        missing = sorted(name for name in used if not (TILE_FOLDER / name).is_file())
        self.assertEqual(missing, [])

    def test_map_center_is_inside_a_clear_plaza_without_roads(self):
        self.assertIn((50, 50), STAGE.plaza)
        self.assertFalse(STAGE.roads & STAGE.plaza)
        for item in STANDING:
            self.assertFalse(item.cells() & STAGE.plaza, item)

    def test_roads_are_a_few_short_winding_pieces(self):
        remaining, sizes = set(STAGE.roads), []
        while remaining:
            waiting = [remaining.pop()]
            size = 1
            while waiting:
                column, row = waiting.pop()
                for neighbor in ((column + 1, row), (column - 1, row), (column, row + 1), (column, row - 1)):
                    if neighbor in remaining:
                        remaining.remove(neighbor)
                        waiting.append(neighbor)
                        size += 1
            sizes.append(size)
        self.assertGreaterEqual(len(sizes), 5)  # 끊어진 길이 여러 가닥
        self.assertLessEqual(max(sizes), 40)  # 길게 이어지지 않는다
        self.assertLess(len(STAGE.roads), 250)  # 길이 많지 않다
        straight = {0, 1, 2, 4, 5, 8, 10}
        masks = {neighbor_mask(STAGE.roads, *cell) for cell in STAGE.roads}
        self.assertTrue(masks - straight)  # 꺾이는 길이 있다

    def test_standing_objects_stay_inside_the_map_and_off_roads_river_and_walls(self):
        blocked = STAGE.roads | STAGE.river | STAGE.walls
        for item in STANDING:
            for column, row in item.cells():
                self.assertTrue(0 <= column < 100 and 0 <= row < 100, item)
            self.assertFalse(item.cells() & blocked, item)

    def test_standing_objects_do_not_overlap_each_other(self):
        seen = set()
        for item in STANDING:
            self.assertFalse(item.cells() & seen, item)
            seen |= item.cells()

    def test_river_flows_from_top_to_bottom_as_one_connected_stream(self):
        start = next(cell for cell in STAGE.river if cell[1] == 0)
        found, waiting = {start}, [start]
        while waiting:
            column, row = waiting.pop()
            for neighbor in ((column + 1, row), (column - 1, row), (column, row + 1), (column, row - 1)):
                if neighbor in STAGE.river and neighbor not in found:
                    found.add(neighbor)
                    waiting.append(neighbor)
        self.assertEqual(found, STAGE.river)
        self.assertTrue(any(cell[1] == 99 for cell in found))

    def test_road_crossing_the_river_uses_a_bridge(self):
        crossings = STAGE.roads & STAGE.river
        self.assertEqual(len(crossings), 1)
        column, row = next(iter(crossings))
        self.assertEqual(STAGE.base[row][column], "water/bridge_horizontal.png")

    def test_all_four_tree_sizes_are_used(self):
        sizes = {(item.width, item.height) for item in STANDING if "/tree_" in item.image}
        self.assertEqual(sizes, set(stage_map.TREE_SIZES))

    def test_forest_is_denser_near_the_mountains_than_in_the_village(self):
        edge = sum(1 for item in STANDING if min(item.column, item.row, 99 - item.column, 99 - item.row) < 20)
        middle = sum(1 for item in STANDING if 30 <= item.column < 70 and 30 <= item.row < 70)
        self.assertGreater(edge / 6400, middle / 1600 * 2)


    def test_rocks_walls_and_river_block_but_bridge_and_plaza_do_not(self):
        stage = stage_map.build_stage1_map()
        blocked = stage.blocked_cells()
        rocks = [item for item in stage.objects if item.image.startswith("rocks/rock_large")]
        self.assertTrue(rocks)
        self.assertTrue(rocks[0].cells() <= blocked)
        self.assertTrue(stage.walls <= blocked)
        self.assertTrue((stage.river - stage.roads) <= blocked)
        self.assertFalse((stage.river & stage.roads) & blocked)
        self.assertFalse(stage.plaza & blocked)

    def test_tree_blocks_only_its_trunk_not_its_branches(self):
        tree = stage_map.MapObject("trees/tree_pine_1x2.png", 10, 20, 1, 2)
        stage = stage_map.Stage1Map(100, 100, [], [tree])
        self.assertEqual(stage.blocked_cells(), set())  # 나무 칸 전체를 막지 않는다
        trunks = stage.trunk_rects()
        self.assertEqual(list(trunks), [(10, 21)])  # 줄기는 맨 아래 칸에만 있다
        left, top, width, height = trunks[(10, 21)][0]
        self.assertEqual(left + width / 2, 10 * 50 + 25)  # 나무 가운데

    def test_wide_tree_trunk_is_at_the_middle_of_its_width(self):
        tree = stage_map.MapObject("trees/tree_pine_2x2.png", 10, 20, 2, 2)
        stage = stage_map.Stage1Map(100, 100, [], [tree])
        left, _, width, _ = next(iter(stage.trunk_rects().values()))[0]
        self.assertEqual(left + width / 2, 11 * 50)


if __name__ == "__main__":
    unittest.main()
