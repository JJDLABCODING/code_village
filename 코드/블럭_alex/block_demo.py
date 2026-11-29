"""Run a small, interactive demonstration of the block assembly rules."""

from dataclasses import dataclass

import pygame

from block_rules import Block, BlockKind, Slot


SIZE = (1024, 680)
BLOCKS = (
    ("시작", BlockKind.ACTION, (57, 102, 181)),
    ("조건문", BlockKind.CONDITION, (128, 77, 180)),
    ("비교문", BlockKind.COMPARISON, (143, 67, 126)),
    ("반복문", BlockKind.LOOP, (26, 117, 108)),
    ("대입문", BlockKind.ASSIGNMENT, (148, 81, 43)),
    ("움직이기", BlockKind.ACTION, (57, 102, 181)),
    ("기다리기", BlockKind.ACTION, (57, 102, 181)),
)
WORKSPACE = pygame.Rect(264, 148, 742, 442)
INDENT = 32
SNAP_RADIUS = 22
SLOT_COLORS = {
    Slot.BELOW: (120, 184, 255),
    Slot.RIGHT: (249, 192, 117),
    Slot.BODY: (110, 226, 181),
}


@dataclass
class Drag:
    block: Block
    press: tuple[int, int]
    offset: tuple[int, int]
    position: tuple[int, int]
    original_position: tuple[int, int] | None
    original_parent: tuple[Block, Slot] | None
    active: bool = False


class BlockDemo:
    def __init__(self):
        self.reset()

    def reset(self):
        self.blocks = [Block(kind, 140, 44) for _, kind, _ in BLOCKS]
        self.styles = dict(zip(self.blocks, BLOCKS))
        start, condition, comparison, loop, _, move, wait = self.blocks
        self.parents = {}
        self.roots = {start: (300, 155)}
        self.drag = None
        self.connect(start, Slot.BELOW, condition)
        self.connect(condition, Slot.RIGHT, comparison)
        self.connect(condition, Slot.BODY, loop)
        self.connect(loop, Slot.BODY, move)
        self.connect(condition, Slot.BELOW, wait)
        self.message = "블록을 끌어 조립 화면에 놓거나 색이 표시된 연결점에 맞춰 보세요."

    def connect(self, parent, slot, child):
        parent.connect(slot, child)
        self.parents[child] = (parent, slot)

    def workspace_layout(self):
        rectangles = {}
        connections = {}
        for block, position in self.roots.items():
            group, points = block.layout_with_connections(*position, indent=INDENT)
            rectangles.update(group)
            connections.update(points)
        return rectangles, connections

    def tray_rect(self, index):
        return pygame.Rect(28, 154 + index * 57, 212, 44)

    def palette_available(self, block):
        return block not in self.parents and block not in self.roots

    def start_drag(self, position):
        rectangles, _ = self.workspace_layout()
        for block, rect in reversed(list(rectangles.items())):
            if pygame.Rect(rect.x, rect.y, rect.width, rect.height).collidepoint(position):
                self.pick_up(block, position, (rect.x, rect.y))
                return

        for index, block in enumerate(self.blocks):
            tray = self.tray_rect(index)
            if self.palette_available(block) and tray.collidepoint(position):
                local_rect = block.layout()[block]
                origin = tray.topleft
                offset = (min(position[0] - tray.x, local_rect.width - 1), position[1] - tray.y)
                self.pick_up(block, position, origin, offset)
                return

    def pick_up(self, block, press, origin, offset=None):
        if offset is None:
            offset = (press[0] - origin[0], press[1] - origin[1])
        self.drag = Drag(block, press, offset, origin, self.roots.get(block), self.parents.get(block))

    def move_drag(self, position):
        drag = self.drag
        if drag is None:
            return
        if not drag.active:
            if pygame.Vector2(position).distance_squared_to(drag.press) < 16:
                return
            if drag.original_parent is not None:
                parent, slot = self.parents.pop(drag.block)
                parent.disconnect(slot)
            self.roots.pop(drag.block, None)
            drag.active = True
            self.message = "연결점 가까이에 놓으면 붙고, 빈 곳에 놓으면 따로 배치됩니다."
        drag.position = (position[0] - drag.offset[0], position[1] - drag.offset[1])

    def snap_target(self, connections):
        drag = self.drag
        if drag is None or not drag.active:
            return None
        nearest = None
        distance = SNAP_RADIUS ** 2
        for connection, point in connections.items():
            candidate = pygame.Vector2(drag.position).distance_squared_to(point)
            if candidate < distance and WORKSPACE.contains(self.group_bounds(drag.block, point)):
                nearest = connection
                distance = candidate
        return nearest

    def group_bounds(self, block, position):
        group = block.layout(*position, indent=INDENT)
        right = max(rect.x + rect.width for rect in group.values())
        bottom = max(rect.y + rect.height for rect in group.values())
        return pygame.Rect(*position, right - position[0], bottom - position[1])

    def drop(self, position):
        self.move_drag(position)
        drag = self.drag
        if drag is None:
            return
        if not drag.active:
            self.drag = None
            return
        if not WORKSPACE.collidepoint(position):
            self.cancel_drag()
            return

        _, connections = self.workspace_layout()
        target = self.snap_target(connections)
        if target is not None:
            self.connect(*target, drag.block)
            self.message = "블록을 연결했습니다."
        else:
            bounds = self.group_bounds(drag.block, drag.position).clamp(WORKSPACE)
            self.roots[drag.block] = bounds.topleft
            self.message = "블록을 조립 화면에 배치했습니다."
        self.drag = None

    def cancel_drag(self):
        drag = self.drag
        if drag is None:
            return
        if drag.active:
            if drag.original_parent is not None:
                self.connect(*drag.original_parent, drag.block)
            elif drag.original_position is not None:
                self.roots[drag.block] = drag.original_position
            self.message = "이동을 취소했습니다."
        self.drag = None

    def draw(self, screen, font, title_font):
        screen.fill((18, 25, 39))

        def label(value, x, y, color=(220, 229, 242), typeface=font):
            screen.blit(typeface.render(value, True, color), (x, y))

        def tile(block, rect, muted=False):
            name, _, color = self.styles[block]
            if muted:
                color = (51, 63, 82)
            pygame.draw.rect(screen, color, rect, border_radius=7)
            label(name, rect.x + 12, rect.y + 10)

        def draw_group(rectangles):
            for block, rect in rectangles.items():
                tile(block, pygame.Rect(rect.x, rect.y, rect.width, rect.height))

        label("블록 조립 연습", 28, 22, typeface=title_font)
        label("마우스 드래그로 이동   ·   R 예제 초기화   ·   Esc 이동 취소", 28, 69)
        pygame.draw.rect(screen, (27, 37, 55), (18, 110, 232, 480), border_radius=14)
        pygame.draw.rect(screen, (27, 37, 55), (264, 110, 742, 480), border_radius=14)
        label("블록 목록", 28, 118)
        label("조립 화면", 282, 118)
        for index, (slot, name) in enumerate(zip(Slot, ("아래", "오른쪽", "하위"))):
            label(name, 750 + index * 80, 118, SLOT_COLORS[slot])

        rectangles, connections = self.workspace_layout()
        drag = self.drag
        moving = drag is not None and drag.active
        for index, block in enumerate(self.blocks):
            tile(block, self.tray_rect(index), block in rectangles or (moving and block is drag.block))

        screen.set_clip(WORKSPACE)
        draw_group(rectangles)
        if moving:
            target = self.snap_target(connections)
            for connection, point in connections.items():
                pygame.draw.circle(screen, SLOT_COLORS[connection[1]], point, 5)
            if target is not None:
                x, y = connections[target]
                rect = drag.block.layout()[drag.block]
                outline = pygame.Rect(x, y, rect.width, rect.height)
                pygame.draw.rect(screen, SLOT_COLORS[target[1]], outline, 3, border_radius=7)
        screen.set_clip(None)
        if moving:
            draw_group(drag.block.layout(*drag.position, indent=INDENT))
            if target is not None:
                pygame.draw.circle(screen, SLOT_COLORS[target[1]], connections[target], 8, 2)
        label(self.message, 28, 620, (255, 220, 137))

def main():
    pygame.display.init()
    pygame.font.init()
    try:
        screen = pygame.display.set_mode(SIZE)
        pygame.display.set_caption("코드빌리지 | 블록 조립 연습")
        font_path = pygame.font.match_font("malgungothic,notosanscjkkr,applegothic")
        font = pygame.font.Font(font_path, 19)
        title_font = pygame.font.Font(font_path, 34)
        clock = pygame.time.Clock()
        demo = BlockDemo()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    demo.start_drag(event.pos)
                elif event.type == pygame.MOUSEMOTION:
                    demo.move_drag(event.pos)
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    demo.drop(event.pos)
                elif event.type == pygame.WINDOWFOCUSLOST:
                    demo.cancel_drag()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        demo.cancel_drag()
                    elif event.key == pygame.K_r:
                        demo.reset()
            demo.draw(screen, font, title_font)
            pygame.display.flip()
            clock.tick(60)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
