import unittest

from block_demo import BlockDemo
from block_rules import Slot


class BlockDemoDragTests(unittest.TestCase):
    def setUp(self):
        self.demo = BlockDemo()
        self.start, self.condition, self.comparison, self.loop, self.assignment, self.move, self.wait = (
            self.demo.blocks
        )

    def grab(self, block):
        rect = self.demo.workspace_layout()[0][block]
        self.demo.start_drag((rect.x + 10, rect.y + 10))

    def drop_at(self, point):
        dx, dy = self.demo.drag.offset
        cursor = (point[0] + dx, point[1] + dy)
        self.demo.move_drag(cursor)
        self.demo.drop(cursor)

    def test_palette_block_can_move_freely_and_snap_right(self):
        self.demo.start_drag(self.demo.tray_rect(4).center)
        self.drop_at((520, 420))
        self.assertEqual(self.demo.roots[self.assignment], (520, 420))

        self.grab(self.assignment)
        point = self.demo.workspace_layout()[1][self.comparison, Slot.RIGHT]
        self.drop_at(point)
        self.assertEqual(self.demo.parents[self.assignment], (self.comparison, Slot.RIGHT))

    def test_dragged_stack_keeps_its_children_and_snaps_into_body(self):
        self.grab(self.loop)
        self.drop_at((520, 420))
        self.assertEqual(self.demo.parents[self.move], (self.loop, Slot.BODY))

        self.grab(self.loop)
        point = self.demo.workspace_layout()[1][self.condition, Slot.BODY]
        self.drop_at(point)
        self.assertEqual(self.demo.parents[self.loop], (self.condition, Slot.BODY))

    def test_click_and_drop_outside_keep_original_connection(self):
        original = self.demo.workspace_layout()[0]
        self.grab(self.loop)
        self.demo.drop(self.demo.drag.press)
        self.assertEqual(self.demo.workspace_layout()[0], original)

        self.grab(self.loop)
        self.drop_at((20, 20))
        self.assertEqual(self.demo.workspace_layout()[0], original)
