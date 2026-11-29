"""Pygame에서 블록 연결과 배치를 확인하는 데모."""

import pygame

from block_rules import Block, BlockKind, Slot, layout_blocks


BLOCKS = {
    BlockKind.BASIC: ("동작", "#286047"),
    BlockKind.CONDITION: ("조건문", "#6945a0"),
    BlockKind.LOOP: ("반복문", "#285b98"),
    BlockKind.COMPARISON: ("비교문", "#935719"),
    BlockKind.ASSIGNMENT: ("대입문", "#9b4352"),
}
SLOTS = {
    Slot.BELOW: "아래 [↓]",
    Slot.RIGHT: "오른쪽 [→]",
    Slot.BODY: "들여쓰기 [Enter]",
}


class Demo:
    def __init__(self):
        self.reset()

    def reset(self):
        self.root = Block(BlockKind.CONDITION)
        self.selected = self.root
        self.kind = BlockKind.BASIC
        self.history = []
        self.scroll = 0
        self.message = "연결할 블록 종류와 연결 위치를 선택하세요."

    def add(self, slot):
        child = Block(self.kind)
        try:
            self.selected.attach(slot, child)
        except ValueError as error:
            self.message = str(error)
            return
        self.history.append((self.selected, slot))
        self.selected = child
        self.message = "블록을 연결했습니다. 캔버스에서 다른 블록을 선택할 수 있습니다."

    def undo(self):
        if self.history:
            self.selected, slot = self.history.pop()
            self.selected.detach(slot)
            self.message = "마지막 연결을 취소했습니다."

    def rectangles(self):
        return {
            block: pygame.Rect(rect.x, rect.y, rect.width, rect.height)
            for block, rect in layout_blocks(self.root, 30, 134 - self.scroll).items()
        }


def main():
    pygame.init()
    try:
        run()
    finally:
        pygame.quit()


def run():
    screen = pygame.display.set_mode((960, 640))
    pygame.display.set_caption("코드마을 · 블록 조립 데모")
    font = pygame.font.SysFont("malgungothic,notosanscjkkr", 19)
    clock = pygame.time.Clock()
    demo = Demo()
    canvas = pygame.Rect(18, 118, 924, 440)
    palette = {
        kind: pygame.Rect(18 + index * 184, 64, 174, 40)
        for index, kind in enumerate(BLOCKS)
    }
    buttons = {
        slot: pygame.Rect(18 + index * 156, 571, 148, 34)
        for index, slot in enumerate(SLOTS)
    }
    undo_button = pygame.Rect(510, 571, 172, 34)
    reset_button = pygame.Rect(692, 571, 172, 34)
    shortcuts = {
        pygame.K_DOWN: Slot.BELOW,
        pygame.K_RIGHT: Slot.RIGHT,
        pygame.K_RETURN: Slot.BODY,
    }

    def label(text, x, y):
        screen.blit(font.render(text, True, "#f4f7ff"), (x, y))

    def tile(rect, text, color, selected=False):
        pygame.draw.rect(screen, color, rect, border_radius=4)
        if selected:
            pygame.draw.rect(screen, "#ffdd80", rect, 2, border_radius=4)
        label(text, rect.x + 8, rect.y + 3)

    while True:
        rectangles = demo.rectangles()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                if event.key in shortcuts:
                    demo.add(shortcuts[event.key])
                elif event.key == pygame.K_z:
                    demo.undo()
                elif event.key == pygame.K_r:
                    demo.reset()
            elif event.type == pygame.MOUSEWHEEL:
                content_bottom = max(rect.bottom for rect in rectangles.values())
                max_scroll = max(0, content_bottom + demo.scroll - canvas.bottom + 12)
                demo.scroll = max(0, min(max_scroll, demo.scroll - event.y * 48))
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for kind, rect in palette.items():
                    if rect.collidepoint(event.pos):
                        demo.kind = kind
                if canvas.collidepoint(event.pos):
                    for block, rect in reversed(list(demo.rectangles().items())):
                        if rect.collidepoint(event.pos):
                            demo.selected = block
                            break
                for slot, rect in buttons.items():
                    if rect.collidepoint(event.pos):
                        demo.add(slot)
                if undo_button.collidepoint(event.pos):
                    demo.undo()
                elif reset_button.collidepoint(event.pos):
                    demo.reset()

        screen.fill("#182233")
        label("블록 조립 · 위에서 종류를 고르고 캔버스에서 부모 블록을 선택하세요.", 18, 20)
        for kind, rect in palette.items():
            name, color = BLOCKS[kind]
            tile(rect, name, color, kind is demo.kind)

        pygame.draw.rect(screen, "#101828", canvas)
        screen.set_clip(canvas)
        for block, rect in demo.rectangles().items():
            name, color = BLOCKS[block.kind]
            tile(rect, name, color, block is demo.selected)
        screen.set_clip(None)

        for slot, rect in buttons.items():
            color = "#354e74" if demo.selected.can_attach(slot) else "#343946"
            tile(rect, SLOTS[slot], color)
        tile(undo_button, "되돌리기 [Z]", "#354e74")
        tile(reset_button, "초기화 [R]", "#354e74")
        label(demo.message, 18, 609)
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
