"""Rules and grid positions for assembling rectangular coding blocks."""

from enum import Enum


class BlockKind(Enum):
    RECT = "rect"
    IF = "if"
    LOOP = "loop"
    COMPARE = "compare"
    ASSIGN = "assign"


class Block:
    def __init__(self, kind: BlockKind, label: str = ""):
        self.kind = kind
        self.label = label
        self._connections: dict[str, Block] = {}
        self._parent: Block | None = None

    def connect_below(self, block: "Block") -> None:
        self._connect("below", block)

    def allows_right(self, kind: BlockKind) -> bool:
        return self.kind is BlockKind.IF and kind not in (BlockKind.IF, BlockKind.LOOP)

    def connect_right(self, block: "Block") -> None:
        if not self.allows_right(block.kind):
            raise ValueError("These block kinds cannot connect on the right.")
        self._connect("right", block)

    def allows_body(self) -> bool:
        return self.kind in (BlockKind.IF, BlockKind.LOOP)

    def connect_body(self, block: "Block") -> None:
        if not self.allows_body():
            raise ValueError("This block kind cannot contain other blocks.")
        self._connect("body", block)

    def _connect(self, slot: str, block: "Block") -> None:
        if slot in self._connections:
            raise ValueError("This connection is already occupied.")
        if block._parent is not None:
            raise ValueError("This block is already connected.")

        ancestor = self
        while ancestor is not None:
            if ancestor is block:
                raise ValueError("A connection cannot form a cycle.")
            ancestor = ancestor._parent

        self._connections[slot] = block
        block._parent = self

    def connected_block(self, slot: str) -> "Block | None":
        """Return the block attached at this slot, if any."""
        return self._connections.get(slot)

    def disconnect(self, slot: str) -> "Block":
        """Remove and return the block at 'below', 'right', or 'body'."""
        block = self._connections.pop(slot)
        block._parent = None
        return block

    def layout(self) -> list[tuple["Block", int, int]]:
        """Return each block with its zero-based grid column and row."""
        positions = []
        self._place(0, 0, positions)
        return positions

    def _place(
        self, column: int, row: int, positions: list[tuple["Block", int, int]]
    ) -> int:
        positions.append((self, column, row))
        next_row = row + 1

        right = self._connections.get("right")
        if right is not None:
            next_row = right._place(column + 1, row, positions)

        body = self._connections.get("body")
        if body is not None:
            next_row = body._place(column + 1, next_row, positions)

        below = self._connections.get("below")
        if below is not None:
            next_row = below._place(column, next_row, positions)

        return next_row
