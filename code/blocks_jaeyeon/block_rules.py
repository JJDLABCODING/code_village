"""블록 연결 규칙과 화면에 배치할 직사각형 좌표를 정의한다."""

from dataclasses import dataclass, field
from enum import Enum


class BlockKind(Enum):
    BASIC = "basic"
    CONDITION = "condition"
    LOOP = "loop"
    COMPARISON = "comparison"
    ASSIGNMENT = "assignment"


class Slot(Enum):
    BELOW = "below"
    RIGHT = "right"
    BODY = "body"


@dataclass(frozen=True)
class Rect:
    x: int
    y: int
    width: int
    height: int


@dataclass(eq=False, frozen=True)
class Block:
    kind: BlockKind = BlockKind.BASIC
    width: int = 120
    height: int = 32
    _children: dict = field(default_factory=dict, init=False, repr=False)
    _parent: "Block | None" = field(default=None, init=False, repr=False)

    def __post_init__(self):
        if self.width <= 0 or self.height <= 0:
            raise ValueError("블록의 가로와 세로 길이는 양수여야 합니다.")

    def can_attach(self, slot: Slot) -> bool:
        if slot is Slot.BELOW:
            return True
        if slot is Slot.RIGHT:
            return self.kind in {
                BlockKind.CONDITION, BlockKind.LOOP,
                BlockKind.COMPARISON, BlockKind.ASSIGNMENT,
            }
        if slot is Slot.BODY:
            return self.kind in {BlockKind.CONDITION, BlockKind.LOOP}
        return False

    def attach(self, slot: Slot, child: "Block") -> None:
        if not self.can_attach(slot):
            raise ValueError("이 블록에는 해당 위치로 연결할 수 없습니다.")
        if slot in self._children or child._parent is not None:
            raise ValueError("연결 위치 또는 대상 블록이 이미 사용 중입니다.")

        ancestor = self
        while ancestor is not None:
            if ancestor is child:
                raise ValueError("블록을 자신이나 자신의 하위 블록에 연결할 수 없습니다.")
            ancestor = ancestor._parent

        self._children[slot] = child
        object.__setattr__(child, "_parent", self)

    def detach(self, slot: Slot) -> "Block | None":
        child = self._children.pop(slot, None)
        if child is not None:
            object.__setattr__(child, "_parent", None)
        return child


def layout_blocks(
    root: Block, x: int = 0, y: int = 0, *, indent: int = 24
) -> dict[Block, Rect]:
    """루트부터 연결된 각 블록의 좌표를 계산한다."""
    if indent <= 0:
        raise ValueError("들여쓰기 간격은 양수여야 합니다.")

    rectangles = {}

    def place(block: Block, left: int, top: int) -> int:
        rectangles[block] = Rect(left, top, block.width, block.height)
        bottom = top + block.height

        right = block._children.get(Slot.RIGHT)
        if right is not None:
            bottom = max(bottom, place(right, left + block.width, top))

        body = block._children.get(Slot.BODY)
        if body is not None:
            bottom = place(body, left + indent, bottom)

        below = block._children.get(Slot.BELOW)
        if below is not None:
            bottom = place(below, left, bottom)

        return bottom

    place(root, x, y)
    return rectangles
