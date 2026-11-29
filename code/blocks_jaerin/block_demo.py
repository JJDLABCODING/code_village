"""Interactive Pygame preview of block assembly rules."""

from copy import deepcopy

import pygame

from block_rules import Block, BlockKind


COLORS = {
    BlockKind.RECT: (174, 226, 197),
    BlockKind.IF: (248, 191, 156),
    BlockKind.LOOP: (210, 195, 247),
    BlockKind.COMPARE: (177, 214, 250),
    BlockKind.ASSIGN: (244, 190, 220),
}
BLOCK_TEXT = "#24332d"
LABELS = {
    BlockKind.RECT: "행동",
    BlockKind.IF: "조건문",
    BlockKind.LOOP: "반복문",
    BlockKind.COMPARE: "비교문",
    BlockKind.ASSIGN: "대입문",
}
CONNECTIONS = {
    "below": Block.connect_below,
    "right": Block.connect_right,
    "body": Block.connect_body,
}
BOARD = pygame.Rect(264, 144, 812, 486)
PALETTE = pygame.Rect(24, 144, 208, 294)
PREVIEW_WIDTH = 124
BLOCK_WIDTH = 170
BLOCK_HEIGHT = 38
BLOCK_GAP = 10
BODY_INDENT = 24
BODY_MIN_HEIGHT = 48
FOOT_HEIGHT = 14
SPINE_WIDTH = 16
BELOW_REACH = 76
CONDITION_BELOW_REACH = 116
INNER_DROP_OVERLAP = 12


class Demo:
    def __init__(self):
        self.drag = None
        self.roots = []
        self.history = []
        self.redo_history = []
        self.scroll = [0, 0]
        self.message = "왼쪽의 블록을 조립판으로 끌어다 놓으세요."

    def reset(self):
        if not self.roots:
            return
        self.history.append(self.roots)
        self.redo_history.clear()
        self.roots = []
        self.scroll = [0, 0]
        self.message = "조립판을 초기화했습니다."

    def drop(self, source, target=None, position=None):
        new_block = isinstance(source, BlockKind)
        if new_block and target is None and position is None:
            return
        block = Block(source, LABELS[source]) if new_block else source
        self.history.append(deepcopy(self.roots))
        self.redo_history.clear()
        if not new_block:
            self.detach(block)

        if target is not None:
            parent, slot = target
            previous = None
            if slot == "below" and parent.connected_block("below") is not None:
                previous = parent.disconnect("below")
            CONNECTIONS[slot](parent, block)
            if previous is not None:
                tail = block
                while tail.connected_block("below") is not None:
                    tail = tail.connected_block("below")
                tail.connect_below(previous)
            self.message = f"{block.label} 블록을 연결했습니다."
        elif position is not None:
            x = position[0] - BOARD.x + self.scroll[0]
            y = position[1] - BOARD.y + self.scroll[1]
            self.roots.append((block, x, y))
            self.message = f"{block.label} 블록을 놓았습니다."
        else:
            self.message = "블록을 뗐습니다. 실행 취소로 복원할 수 있습니다."

    def detach(self, block):
        for index, (root, _, _) in enumerate(self.roots):
            if root is block:
                self.roots.pop(index)
                return
        for parent, _, _, _, _ in self.layout():
            for slot in CONNECTIONS:
                if parent.connected_block(slot) is block:
                    parent.disconnect(slot)
                    return

    def undo(self):
        if self.history:
            self.redo_history.append(self.roots)
            self.roots = self.history.pop()
            self.scroll_by(0, 0)
            self.message = "마지막 조립 변경을 취소했습니다."

    def redo(self):
        if self.redo_history:
            self.history.append(self.roots)
            self.roots = self.redo_history.pop()
            self.scroll_by(0, 0)
            self.message = "취소한 조립 변경을 다시 실행했습니다."

    def layout(self):
        positions = []
        for root, root_x, root_y in self.roots:
            blocks = [block for block, _, _ in root.layout()]

            # Measure children first so an outer block can fit its whole body.
            heights = {}
            stack_heights = {}
            for block in reversed(blocks):
                height = BLOCK_HEIGHT
                if block.allows_body():
                    body_height = stack_heights.get(block.connected_block("body"), 0)
                    height += max(BODY_MIN_HEIGHT, body_height + 2 * BLOCK_GAP) + FOOT_HEIGHT
                heights[block] = height

                below = block.connected_block("below")
                right = block.connected_block("right")
                vertical_height = height
                if below is not None:
                    vertical_height += BLOCK_GAP + stack_heights[below]
                stack_heights[block] = max(vertical_height, stack_heights.get(right, 0))

            centers = {root: (root_x, root_y, None)}
            for block in blocks:
                x, y, body_limit = centers[block]
                height = heights[block]
                positions.append((block, x, y, height, body_limit))

                right = block.connected_block("right")
                if right is not None:
                    centers[right] = (x + BLOCK_WIDTH + BLOCK_GAP, y, body_limit)

                body = block.connected_block("body")
                if body is not None:
                    container_bottom = y - BLOCK_HEIGHT // 2 + height
                    centers[body] = (x + BODY_INDENT, y + BLOCK_HEIGHT + BLOCK_GAP, container_bottom)

                below = block.connected_block("below")
                if below is not None:
                    centers[below] = (x, y + height + BLOCK_GAP, body_limit)

        return positions

    def scroll_by(self, dx, dy):
        positions = self.layout()
        right = max((x + BLOCK_WIDTH // 2 for _, x, _, _, _ in positions), default=0)
        bottom = max((y - BLOCK_HEIGHT // 2 + height + BELOW_REACH for _, _, y, height, _ in positions), default=0)
        for axis, delta, edge, visible in (
            (0, dx, right, BOARD.width), (1, dy, bottom, BOARD.height)
        ):
            limit = max(0, edge - visible)
            self.scroll[axis] = min(limit, max(0, self.scroll[axis] + delta))


def draw(screen, font, title_font, demo, pointer=None):
    if pointer is None:
        pointer = pygame.mouse.get_pos()
    buttons = []
    sources = []
    targets = []
    screen.fill("#f3f4f6")

    def label(value, position, color="#202830", large=False):
        face = title_font if large else font
        screen.blit(face.render(value, True, color), position)

    def button(rect, value, color, square_bottom_left=False, text_color="#ffffff"):
        bottom_left = 0 if square_bottom_left else -1
        pygame.draw.rect(screen, color, rect, border_radius=12, border_bottom_left_radius=bottom_left)
        rendered = font.render(value, True, text_color)
        screen.blit(rendered, rendered.get_rect(center=rect.center))

    def draw_shape(surface, rect, color, header, footer):
        spine = pygame.Rect(rect.left, rect.top + header - 4, SPINE_WIDTH, rect.height - header - footer + 8)
        foot = pygame.Rect(rect.left, rect.bottom - footer, rect.width, footer)
        pygame.draw.rect(surface, color, spine)
        pygame.draw.rect(surface, color, foot, border_radius=6, border_bottom_left_radius=0)
        return spine, foot

    label("코드빌리지  /  블록 조립", (24, 22), large=True)
    label("조건문과 반복문의 빈 공간에 블록을 넣어 보세요.", (24, 67))
    label("블록 목록", (24, 110), large=True)
    label("조립판", (264, 110), large=True)
    label("방향키로 이동  ·  마우스 휠로 위아래 이동", (680, 116), "#475569")

    for index, kind in enumerate(BlockKind):
        rect = pygame.Rect(24, 156 + index * 56, 208, 42)
        header = rect
        if kind in (BlockKind.IF, BlockKind.LOOP):
            draw_shape(screen, rect, COLORS[kind], 25, 8)
            header = pygame.Rect(rect.left, rect.top, rect.width, 25)
        button(header, LABELS[kind], COLORS[kind], square_bottom_left=header is not rect, text_color=BLOCK_TEXT)
        sources.append((rect, kind))

    for index, (caption, action) in enumerate((
        ("실행 취소", demo.undo), ("다시 실행", demo.redo), ("초기화", demo.reset)
    )):
        rect = pygame.Rect(24, 458 + index * 48, 208, 38)
        button(rect, caption, "#383b40")
        buttons.append((rect, action))

    pygame.draw.rect(screen, "#e5e7eb", BOARD)
    screen.set_clip(BOARD)
    drag_kind = demo.drag.kind if isinstance(demo.drag, Block) else demo.drag
    moving = set()
    if isinstance(demo.drag, Block):
        moving = {block for block, _, _ in demo.drag.layout()}

    container = drag_kind in (BlockKind.IF, BlockKind.LOOP)
    preview_rect = pygame.Rect(0, 0, PREVIEW_WIDTH, 52 if container else 32)
    preview_rect.center = pointer
    preview_contact = preview_rect.inflate(2, 2)
    active_edge = None
    touched_edge = None
    overlap_edge = None

    def check_edge(block, slot, area, guide, start, end):
        nonlocal active_edge, touched_edge
        edge = (block, slot, area, guide, start, end)
        if area.collidepoint(pointer):
            active_edge = edge
        aligned = guide.left <= pointer[0] < guide.right or guide.top <= pointer[1] < guide.bottom
        if aligned and guide.colliderect(preview_contact):
            touched_edge = edge

    for block, x, y, height, body_limit in demo.layout():
        rect = pygame.Rect(0, 0, BLOCK_WIDTH, BLOCK_HEIGHT)
        rect.center = (BOARD.x + x - demo.scroll[0], BOARD.y + y - demo.scroll[1])
        frame = pygame.Rect(rect.left, rect.top, rect.width, height)
        pieces = [rect]
        if block.allows_body():
            pieces.extend(draw_shape(screen, frame, COLORS[block.kind], BLOCK_HEIGHT, FOOT_HEIGHT))
        button(rect, block.label, COLORS[block.kind], square_bottom_left=block.allows_body(), text_color=BLOCK_TEXT)
        sources.extend((piece.clip(BOARD), block) for piece in pieces)
        if demo.drag is None or block in moving:
            continue
        for piece in pieces:
            area = piece.clip(BOARD)
            if area.collidepoint(pointer):
                overlap_edge = (block, "below", area, area, frame.bottomleft, frame.bottomright)

        if block.allows_body() and block.connected_block("body") is None:
            guide = pygame.Rect(
                rect.left + SPINE_WIDTH, rect.bottom, rect.width - SPINE_WIDTH,
                height - BLOCK_HEIGHT - FOOT_HEIGHT,
            ).clip(BOARD)
            opening = guide.copy()
            opening.width += PREVIEW_WIDTH // 2
            opening = opening.clip(BOARD)
            check_edge(block, "body", opening, guide, guide.topleft, guide.topright)

        reach = CONDITION_BELOW_REACH if block.kind is BlockKind.IF else BELOW_REACH
        top = frame.bottom
        bottom = frame.bottom + reach
        guide_bottom = frame.bottom + BELOW_REACH
        if body_limit is not None:
            # Include the lower edge of the inner block and the container foot.
            # Stop at the foot so a drop below it belongs to the outer block.
            top -= INNER_DROP_OVERLAP
            screen_limit = BOARD.y + body_limit - demo.scroll[1]
            bottom = min(bottom, screen_limit)
            guide_bottom = min(guide_bottom, screen_limit - FOOT_HEIGHT)
        below = pygame.Rect(frame.left, top, frame.width, max(0, bottom - top))
        below = below.inflate(PREVIEW_WIDTH, 0).clip(BOARD)
        if block.connected_block("below") is None:
            guide = pygame.Rect(frame.left, frame.bottom, frame.width, max(0, guide_bottom - frame.bottom))
            guide = guide.inflate(PREVIEW_WIDTH, 0).clip(BOARD)
            check_edge(block, "below", below, guide, frame.bottomleft, frame.bottomright)

        right = pygame.Rect(rect.right, rect.top, 110, rect.height).clip(BOARD)
        if (
            block.allows_right(drag_kind)
            and block.connected_block("right") is None
        ):
            check_edge(block, "right", right, right, rect.topright, rect.bottomright)

    if overlap_edge is not None:
        active_edge = overlap_edge
    if active_edge is not None:
        block, slot, area, _, _, _ = active_edge
        targets.append((area, (block, slot)))

    highlight = active_edge if active_edge is not None else touched_edge
    if highlight is not None:
        _, _, _, guide, start, end = highlight
        if guide.colliderect(preview_contact):
            pygame.draw.line(screen, "#a66e00", start, end, width=3)

    screen.set_clip(None)
    label(demo.message, (264, 647), "#72500e")
    if drag_kind is not None:
        preview = pygame.Surface(preview_rect.size, pygame.SRCALPHA)
        header = pygame.Rect(0, 0, PREVIEW_WIDTH, 32)
        if container:
            draw_shape(preview, preview.get_rect(), COLORS[drag_kind], header.height, 8)
        pygame.draw.rect(
            preview, COLORS[drag_kind], header, border_radius=12,
            border_bottom_left_radius=0 if container else -1,
        )
        caption = font.render(LABELS[drag_kind], True, BLOCK_TEXT)
        preview.blit(caption, caption.get_rect(center=header.center))
        screen.blit(preview, preview_rect)
    return buttons, sources, targets


def hit(items, position):
    return next((value for rect, value in items if rect.collidepoint(position)), None)


def main():
    pygame.display.init()
    pygame.font.init()
    try:
        screen = pygame.display.set_mode((1100, 690))
        pygame.display.set_caption("코드빌리지 - 블록 조립")
        font_path = pygame.font.match_font("gulim,nanumgothic,malgungothic,notosanskr,notosanscjkkr,applegothic")
        font = pygame.font.Font(font_path, 17)
        title_font = pygame.font.Font(font_path, 26)
        title_font.set_bold(True)
        clock = pygame.time.Clock()
        demo = Demo()
        drag_start = None
        directions = {
            pygame.K_LEFT: (-100, 0), pygame.K_RIGHT: (100, 0),
            pygame.K_UP: (0, -92), pygame.K_DOWN: (0, 92),
        }

        while True:
            draw(screen, font, title_font, demo)
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
                    if event.key in directions:
                        demo.scroll_by(*directions[event.key])
                if event.type == pygame.WINDOWFOCUSLOST:
                    demo.drag = None
                if event.type == pygame.MOUSEWHEEL:
                    demo.scroll_by(0, -event.y * 92)
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    buttons, sources, _ = draw(screen, font, title_font, demo)
                    action = hit(buttons, event.pos)
                    if action is not None:
                        action()
                    else:
                        demo.drag = hit(reversed(sources), event.pos)
                        drag_start = event.pos
                if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    source = demo.drag
                    if source is not None and event.pos != drag_start:
                        _, _, targets = draw(screen, font, title_font, demo, event.pos)
                        if BOARD.collidepoint(event.pos):
                            target = hit(reversed(targets), event.pos)
                            demo.drop(source, target, event.pos)
                        elif PALETTE.collidepoint(event.pos):
                            demo.drop(source)
                    demo.drag = None
            clock.tick(60)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
