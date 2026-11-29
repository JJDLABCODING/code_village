import unittest

from block_rules import Block, BlockKind


class BlockRulesTests(unittest.TestCase):
    def test_every_kind_accepts_a_block_below(self):
        for kind in BlockKind:
            with self.subTest(kind=kind):
                parent = Block(kind)
                child = Block(BlockKind.RECT)
                parent.connect_below(child)
                self.assertEqual(parent.layout(), [(parent, 0, 0), (child, 0, 1)])

    def test_non_conditions_reject_right_connection(self):
        for kind in BlockKind:
            if kind is not BlockKind.IF:
                with self.subTest(kind=kind), self.assertRaises(ValueError):
                    Block(kind).connect_right(Block(BlockKind.RECT))

    def test_condition_can_attach_below_another_condition_only(self):
        parent = Block(BlockKind.IF)
        child = Block(BlockKind.IF)
        with self.assertRaises(ValueError):
            parent.connect_right(child)
        parent.connect_below(child)
        self.assertIs(parent.connected_block("below"), child)

    def test_loop_can_attach_below_a_condition_but_not_on_its_right(self):
        parent = Block(BlockKind.IF)
        loop = Block(BlockKind.LOOP)
        with self.assertRaises(ValueError):
            parent.connect_right(loop)
        parent.connect_below(loop)
        self.assertIs(parent.connected_block("below"), loop)

    def test_condition_accepts_both_connections(self):
        condition = Block(BlockKind.IF)
        comparison = Block(BlockKind.COMPARE)
        action = Block(BlockKind.RECT)
        condition.connect_right(comparison)
        condition.connect_below(action)
        self.assertEqual(condition.layout(), [(condition, 0, 0), (comparison, 1, 0), (action, 0, 1)])

    def test_conditions_and_loops_accept_an_indented_body(self):
        for kind in BlockKind:
            with self.subTest(kind=kind):
                parent = Block(kind)
                child = Block(BlockKind.RECT)
                if kind in (BlockKind.IF, BlockKind.LOOP):
                    parent.connect_body(child)
                    self.assertEqual(parent.layout(), [(parent, 0, 0), (child, 1, 1)])
                    self.assertIs(parent.disconnect("body"), child)
                else:
                    with self.assertRaises(ValueError):
                        parent.connect_body(child)

    def test_occupied_slots_shared_blocks_and_cycles_are_rejected(self):
        first = Block(BlockKind.RECT)
        second = Block(BlockKind.RECT)
        third = Block(BlockKind.RECT)
        first.connect_below(second)
        with self.assertRaises(ValueError):
            first.connect_below(third)
        with self.assertRaises(ValueError):
            third.connect_below(second)
        with self.assertRaises(ValueError):
            second.connect_below(first)
        self.assertIs(first.disconnect("below"), second)
        third.connect_below(second)
        self.assertEqual(third.layout(), [(third, 0, 0), (second, 0, 1)])
