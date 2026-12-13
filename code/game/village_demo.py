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

ZOOM = 1.6  # 게임 화면 확대 배율. 한 셀이 화면에서 50 * 1.6 = 80px로 보인다.
GAME_WIDTH = round(grid.VIEW_WIDTH * ZOOM)  # 11셀 = 880px (창 너비의 약 58%)
GAME_HEIGHT = round(grid.VIEW_HEIGHT * ZOOM)  # 9셀 = 720px
PANEL_WIDTH = 640  # 블록 조립 화면 너비 (창 너비의 약 42%)
BLOCK_SCALE = PANEL_WIDTH / BLOCK_PANEL_SIZE[0]  # 원래 1024px 폭의 조립 화면을 줄여서 붙인다
PANEL_SIZE = (PANEL_WIDTH, round(BLOCK_PANEL_SIZE[1] * BLOCK_SCALE))
WINDOW_SIZE = (GAME_WIDTH + PANEL_WIDTH, GAME_HEIGHT)
SCROLL_SPEED = 300  # 초당 이동하는 배경 픽셀
LINE_COLOR = (60, 36, 24, 110)  # 논밭 위에 겹쳐 그리는 반투명 격자선
FIELD_SPAN = 2  # 논밭 하나가 차지하는 셀 수 (가로 2칸 x 세로 2칸)
FIELD_TILE_PATH = Path(__file__).resolve().parents[2] / "images" / "backgrounds" / "field_tile.png"


def load_field_tile():
    """논밭 그림을 셀 FIELD_SPAN x FIELD_SPAN칸의 화면 크기로 맞춰 불러온다."""
    cell_size = (round(grid.CELL_WIDTH * FIELD_SPAN * ZOOM), round(grid.CELL_HEIGHT * FIELD_SPAN * ZOOM))
    return pygame.transform.smoothscale(pygame.image.load(FIELD_TILE_PATH).convert(), cell_size)


def draw_game_view(surface, camera_x, camera_y, font, tile):
    first_column, last_column, first_row, last_row = grid.visible_cell_range(camera_x, camera_y)
    # 논밭은 FIELD_SPAN칸 단위로 짝을 지어 깐다. 화면 가장자리에서 반쯤 걸친 논밭도 그린다.
    for row in range(first_row - first_row % FIELD_SPAN, last_row, FIELD_SPAN):
        for column in range(first_column - first_column % FIELD_SPAN, last_column, FIELD_SPAN):
            x = round((column * grid.CELL_WIDTH - camera_x) * ZOOM)
            y = round((row * grid.CELL_HEIGHT - camera_y) * ZOOM)
            surface.blit(tile, (x, y))
    lines = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
    vertical, horizontal = grid.grid_lines(camera_x, camera_y)
    for x in vertical:
        pygame.draw.line(lines, LINE_COLOR, (round(x * ZOOM), 0), (round(x * ZOOM), GAME_HEIGHT), 2)
    for y in horizontal:
        pygame.draw.line(lines, LINE_COLOR, (0, round(y * ZOOM)), (GAME_WIDTH, round(y * ZOOM)), 2)
    surface.blit(lines, (0, 0))
    column, row = grid.center_cell(camera_x, camera_y)  # 화면 가운데 셀을 노란 테두리로 표시
    left = round((column * grid.CELL_WIDTH - camera_x) * ZOOM)
    top = round((row * grid.CELL_HEIGHT - camera_y) * ZOOM)
    cell = pygame.Rect(left, top, round(grid.CELL_WIDTH * ZOOM), round(grid.CELL_HEIGHT * ZOOM))
    pygame.draw.rect(surface, (255, 220, 137), cell, 3)
    label = font.render(f"가운데 셀 ({column}, {row})", True, (255, 255, 255))
    surface.blit(label, (8, 8))


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("코드빌리지")
    font_path = pygame.font.match_font("malgungothic,notosanscjkkr,applegothic")
    font = pygame.font.Font(font_path, 19)
    title_font = pygame.font.Font(font_path, 34)
    field_tile = load_field_tile()
    game_view = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
    block_view = pygame.Surface(BLOCK_PANEL_SIZE)
    blocks = BlockDemo()
    clock = pygame.time.Clock()
    camera_x, camera_y = grid.initial_camera()

    def to_panel(position):
        # 화면 좌표를 줄이기 전 조립 화면의 좌표로 되돌린다.
        return round((position[0] - GAME_WIDTH) / BLOCK_SCALE), round(position[1] / BLOCK_SCALE)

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

        draw_game_view(game_view, int(camera_x), int(camera_y), font, field_tile)
        blocks.draw(block_view, font, title_font)
        screen.fill((18, 25, 39))
        screen.blit(game_view, (0, 0))
        screen.blit(pygame.transform.smoothscale(block_view, PANEL_SIZE), (GAME_WIDTH, 0))
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
