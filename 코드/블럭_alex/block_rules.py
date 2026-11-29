"""Connection rules and rectangle layout for the block editor."""

from dataclasses import dataclass, replace
from enum import Enum


@dataclass(frozen=True)
class Rect:
    x: int
    y: int
    width: int
    height: int


class BlockKind(Enum):
    ACTION = "action"
    CONDITION = "condition"
    LOOP = "loop"
    COMPARISON = "comparison"
    ASSIGNMENT = "assignment"


class Slot(Enum):
    BELOW = "below"
    RIGHT = "right"
    BODY = "body"


class Block:
    def __init__(self, kind: BlockKind, width: int, height: int):
        if not isinstance(kind, BlockKind):
            raise TypeError("kind must be a BlockKind.")
        if width <= 0 or height <= 0:
            raise ValueError("Block dimensions must be positive.")
        self._kind = kind
        self._rect = Rect(0, 0, width, height)
        self._connections: dict[Slot, Block] = {}
        self._parent: Block | None = None

    def _supports(self, slot: Slot) -> bool:
        if slot is Slot.RIGHT:
            return self._kind is not BlockKind.ACTION
        if slot is Slot.BODY:
            return self._kind in (BlockKind.CONDITION, BlockKind.LOOP)
        return slot is Slot.BELOW

    def connect(self, slot: Slot, block: "Block") -> None:
        """Attach a free block, preserving both blocks if validation fails."""
        if not isinstance(slot, Slot):
            raise TypeError("slot must be a Slot.")
        if not self._supports(slot):
            raise ValueError(f"This block has no {slot.value} slot.")
        if slot in self._connections:
            raise ValueError("This slot is occupied.")
        if block._parent is not None:
            raise ValueError("This block is already connected.")

        ancestor = self
        while ancestor is not None:
            if ancestor is block:
                raise ValueError("A connection cannot create a cycle.")
            ancestor = ancestor._parent

        self._connections[slot] = block
        block._parent = self

    def disconnect(self, slot: Slot) -> "Block | None":
        """Remove the block in the slot together with its own connections."""
        block = self._connections.pop(slot, None)
        if block is not None:
            block._parent = None
        return block

    def layout(self, x: int = 0, y: int = 0, *, indent: int = 24) -> dict["Block", Rect]:
        """Return the rectangles for this block and all connected blocks."""
        rectangles, _ = self.layout_with_connections(x, y, indent=indent)
        return rectangles

    def layout_with_connections(self, x: int = 0, y: int = 0, *, indent: int = 24):
        """Return block rectangles and the positions of available connections."""
        if indent <= 0:
            raise ValueError("Indent must be positive.")
        rectangles = {}
        connections = {}

        def place(block: Block, left: int, top: int) -> int:
            rect = replace(block._rect, x=left, y=top)
            rectangles[block] = rect
            bottom = top + rect.height

            for slot in (Slot.RIGHT, Slot.BODY, Slot.BELOW):
                if not block._supports(slot):
                    continue
                if slot is Slot.RIGHT:
                    position = (left + rect.width, top)
                elif slot is Slot.BODY:
                    position = (left + indent, bottom)
                else:
                    position = (left, bottom)
                child = block._connections.get(slot)
                if child is None:
                    connections[block, slot] = position
                else:
                    bottom = max(bottom, place(child, *position))
            return bottom

        place(self, x, y)
        return rectangles, connections
