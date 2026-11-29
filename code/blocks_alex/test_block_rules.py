import unittest

from block_rules import Block, BlockKind, Rect, Slot


class BlockRulesTests(unittest.TestCase):
    def test_below_connects_at_the_same_x(self):
        first = Block(BlockKind.ACTION, 100, 20)
        second = Block(BlockKind.ACTION, 70, 15)
        first.connect(Slot.BELOW, second)

        self.assertEqual(first.layout(10, 5)[second], Rect(10, 25, 70, 15))

    def test_only_special_blocks_accept_a_right_connection(self):
        for kind in BlockKind:
            with self.subTest(kind=kind):
                parent = Block(kind, 80, 20)
                right = Block(BlockKind.ACTION, 30, 15)
                if kind is BlockKind.ACTION:
                    with self.assertRaises(ValueError):
                        parent.connect(Slot.RIGHT, right)
                else:
                    parent.connect(Slot.RIGHT, right)
                    self.assertEqual(parent.layout()[right], Rect(80, 0, 30, 15))

    def test_nested_bodies_indent_and_next_block_clears_them(self):
        condition = Block(BlockKind.CONDITION, 100, 20)
        comparison = Block(BlockKind.COMPARISON, 60, 30)
        loop = Block(BlockKind.LOOP, 80, 20)
        action = Block(BlockKind.ACTION, 60, 15)
        next_block = Block(BlockKind.ACTION, 60, 15)
        condition.connect(Slot.RIGHT, comparison)
        condition.connect(Slot.BODY, loop)
        loop.connect(Slot.BODY, action)
        condition.connect(Slot.BELOW, next_block)

        layout = condition.layout(indent=16)
        self.assertEqual(layout[loop], Rect(16, 30, 80, 20))
        self.assertEqual(layout[action], Rect(32, 50, 60, 15))
        self.assertEqual(layout[next_block], Rect(0, 65, 60, 15))

    def test_other_blocks_reject_body_connections(self):
        for kind in (BlockKind.ACTION, BlockKind.COMPARISON, BlockKind.ASSIGNMENT):
            with self.subTest(kind=kind):
                parent = Block(kind, 80, 20)
                with self.assertRaises(ValueError):
                    parent.connect(Slot.BODY, Block(BlockKind.ACTION, 30, 15))

    def test_invalid_connections_preserve_layout_and_detached_block_can_move(self):
        first = Block(BlockKind.ACTION, 80, 20)
        second = Block(BlockKind.ACTION, 80, 20)
        third = Block(BlockKind.ACTION, 80, 20)
        first.connect(Slot.BELOW, second)
        original = first.layout()

        with self.assertRaises(ValueError):
            first.connect(Slot.BELOW, third)
        with self.assertRaises(ValueError):
            third.connect(Slot.BELOW, second)
        with self.assertRaises(ValueError):
            second.connect(Slot.BELOW, first)
        self.assertEqual(first.layout(), original)

        self.assertIs(first.disconnect(Slot.BELOW), second)
        third.connect(Slot.BELOW, second)
        self.assertEqual(third.layout()[second], Rect(0, 20, 80, 20))
