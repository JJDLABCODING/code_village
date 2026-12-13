"""코드빌리지 데모: 왼쪽은 배경 셀 격자 게임 화면, 오른쪽은 블록 조립 화면.

방향키로 게임 화면을 옮기고, 마우스로 블록을 끌어 조립한다. R은 블록 예제 초기화, Esc는 이동 취소다.
"""
import sys
from pathlib import Path

import pygame

# 블록 조립 화면(blocks_alex)을 그대로 가져다 쓴다.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "blocks_alex"))

import world_grid as grid  # noqa: E402
from block_demo import SIZE as BLOCK_PANEL_SIZE, BlockDemo  # noqa: E402

ZOOM = 1.6  # 게임 화면 확대 배율. 한 셀이 화면에서 50 * 1.6 = 80px로 보이고, 9x9셀이 720x720px에 꼭 맞는다.
GAME_WIDTH = round(grid.VIEW_WIDTH * ZOOM)
GAME_HEIGHT = round(grid.VIEW_HEIGHT * ZOOM)
PANEL_WIDTH, PANEL_HEIGHT = BLOCK_PANEL_SIZE
WINDOW_SIZE = (GAME_WIDTH + PANEL_WIDTH, max(GAME_HEIGHT, PANEL_HEIGHT))
SCROLL_SPEED = 300  # 초당 이동하는 배경 픽셀
BACKGROUND_COLOR = (96, 148, 72)
LINE_COLOR = (60, 100, 48)


def draw_game_view(surface, camera_x, camera_y, font):
    surface.fill(BACKGROUND_COLOR)
    vertical, horizontal = grid.grid_lines(camera_x, camera_y)
    for x in vertical:
        pygame.draw.line(surface, LINE_COLOR, (round(x * ZOOM), 0), (round(x * ZOOM), GAME_HEIGHT), 2)
    for y in horizontal:
        pygame.draw.line(surface, LINE_COLOR, (0, round(y * ZOOM)), (GAME_WIDTH, round(y * ZOOM)), 2)
    first_column, _, first_row, _ = grid.visible_cell_range(camera_x, camera_y)
    label = font.render(f"({first_column}, {first_row})", True, (255, 255, 255))
    surface.blit(label, (8, 8))


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("코드빌리지")
    font_path = pygame.font.match_font("malgungothic,notosanscjkkr,applegothic")
    font = pygame.font.Font(font_path, 19)
    title_font = pygame.font.Font(font_path, 34)
    game_view = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
    block_view = pygame.Surface(BLOCK_PANEL_SIZE)
    blocks = BlockDemo()
    clock = pygame.time.Clock()
    camera_x = camera_y = 0.0

    def to_panel(position):
        return position[0] - GAME_WIDTH, position[1]

    running = True
    while running:
        seconds = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if event.pos[0] >= GAME_WIDTH:  # 블록 조립 영역에서만 블록을 잡는다
                    blocks.start_drag(to_panel(event.pos))
            elif event.type == pygame.MOUSEMOTION:
                blocks.move_drag(to_panel(event.pos))
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                blocks.drop(to_panel(event.pos))
            elif event.type == pygame.WINDOWFOCUSLOST:
                blocks.cancel_drag()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    blocks.cancel_drag()
                elif event.key == pygame.K_r:
                    blocks.reset()

        keys = pygame.key.get_pressed()
        camera_x += (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * SCROLL_SPEED * seconds
        camera_y += (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * SCROLL_SPEED * seconds
        camera_x, camera_y = grid.clamp_camera(camera_x, camera_y)

        draw_game_view(game_view, int(camera_x), int(camera_y), font)
        blocks.draw(block_view, font, title_font)
        screen.fill((18, 25, 39))
        screen.blit(game_view, (0, 0))
        screen.blit(block_view, (GAME_WIDTH, 0))
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
