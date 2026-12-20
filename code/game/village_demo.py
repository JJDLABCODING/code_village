"""코드빌리지 데모: 왼쪽은 스테이지 1(산속 마을) 게임 화면, 오른쪽은 블록 조립 화면.

W/A/S/D(상/좌/하/우)로 주인공을 움직이면 화면이 주인공을 따라간다. 마우스로 블록을 끌어 조립한다.
G는 격자선 켜기/끄기, R은 블록 예제 초기화, Esc는 이동 취소다.
"""
import sys
from pathlib import Path

import pygame

# 블록 조립 화면(blocks_alex)을 그대로 가져다 쓴다.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "blocks_alex"))

import world_grid as grid  # noqa: E402
from stage1_map import build_stage1_map  # noqa: E402
from block_demo import SIZE as BLOCK_PANEL_SIZE, BlockDemo  # noqa: E402

ZOOM = 1.6  # 게임 화면 확대 배율. 한 셀이 화면에서 50 * 1.6 = 80px로 보인다.
GAME_WIDTH = round(grid.VIEW_WIDTH * ZOOM)  # 11셀 = 880px (창 너비의 약 58%)
GAME_HEIGHT = round(grid.VIEW_HEIGHT * ZOOM)  # 9셀 = 720px
PANEL_WIDTH = 640  # 블록 조립 화면 너비 (창 너비의 약 42%)
BLOCK_SCALE = PANEL_WIDTH / BLOCK_PANEL_SIZE[0]  # 원래 1024px 폭의 조립 화면을 줄여서 붙인다
PANEL_SIZE = (PANEL_WIDTH, round(BLOCK_PANEL_SIZE[1] * BLOCK_SCALE))
WINDOW_SIZE = (GAME_WIDTH + PANEL_WIDTH, GAME_HEIGHT)
HERO_SPEED = 120  # 주인공이 초당 걷는 맵 픽셀
HERO_AREA_CELLS = (1, 1)  # 주인공이 차지하는 영역: 가로 1셀 x 세로 1셀
HERO_FOLDER = Path(__file__).resolve().parents[2] / "images" / "characters" / "hero"
# 방향별 걷기 그림(가로로 이어 붙인 50x50 프레임)과 초당 프레임 수. 왼쪽은 오른쪽 그림을 뒤집어 쓴다.
HERO_SHEETS = {"down": ("hero_front_walk.png", 12), "up": ("hero_rear_walk.png", 12), "side": ("hero_side_walk.png", 6)}
LINE_COLOR = (0, 0, 0, 45)  # 그림 위에 겹쳐 그리는 반투명 격자선
TILE_FOLDER = Path(__file__).resolve().parents[2] / "images" / "backgrounds"


class TileImages:
    """타일 그림을 처음 쓸 때 한 번만 불러와 (가로 셀 수, 세로 셀 수) 크기의 화면 픽셀로 줄여 둔다."""

    def __init__(self):
        self.cache = {}

    def get(self, image, width=1, height=1):
        key = (image, width, height)
        if key not in self.cache:
            size = (round(grid.CELL_WIDTH * width * ZOOM), round(grid.CELL_HEIGHT * height * ZOOM))
            loaded = pygame.image.load(TILE_FOLDER / image).convert_alpha()
            self.cache[key] = pygame.transform.smoothscale(loaded, size)
        return self.cache[key]


class Hero:
    """1x1 셀 영역을 차지하는 주인공. W/A/S/D로 움직이고 방향에 맞는 걷기 그림을 재생한다."""

    def __init__(self):
        self.width = grid.CELL_WIDTH * HERO_AREA_CELLS[0]
        self.height = grid.CELL_HEIGHT * HERO_AREA_CELLS[1]
        # 시작 위치: 맵 가운데 셀 (50, 50)이 영역 가운데에 오도록 한다.
        self.x = (grid.MAP_COLUMNS // 2) * grid.CELL_WIDTH + grid.CELL_WIDTH / 2 - self.width / 2
        self.y = (grid.MAP_ROWS // 2) * grid.CELL_HEIGHT
        self.facing = "down"
        self.timer = 0.0  # 걷는 동안 흐른 시간
        self.moving = False
        size = round(self.height * ZOOM)  # 영역 높이에 맞춰 도트를 확대 (비율 유지)
        self.frames = {}
        for name, (file, fps) in HERO_SHEETS.items():
            sheet = pygame.image.load(HERO_FOLDER / file).convert_alpha()
            count = sheet.get_width() // sheet.get_height()
            cut = [sheet.subsurface((i * sheet.get_height(), 0, sheet.get_height(), sheet.get_height())) for i in range(count)]
            self.frames[name] = [pygame.transform.scale(f, (size, size)) for f in cut]
        self.right_facing = True

    def update(self, keys, seconds):
        dx = keys[pygame.K_d] - keys[pygame.K_a]
        dy = keys[pygame.K_s] - keys[pygame.K_w]
        self.moving = bool(dx or dy)
        if not self.moving:
            self.timer = 0.0
            return
        if dx:
            self.facing, self.right_facing = "side", dx > 0
        else:
            self.facing = "down" if dy > 0 else "up"
        length = (dx * dx + dy * dy) ** 0.5  # 대각선도 같은 속도로 걷게 한다
        self.x += dx / length * HERO_SPEED * seconds
        self.y += dy / length * HERO_SPEED * seconds
        self.x = min(max(self.x, 0), grid.MAP_WIDTH - self.width)
        self.y = min(max(self.y, 0), grid.MAP_HEIGHT - self.height)
        self.timer += seconds

    def center(self):
        return self.x + self.width / 2, self.y + self.height / 2

    def image(self):
        frames = self.frames[self.facing]
        fps = HERO_SHEETS[self.facing][1]
        frame = frames[int(self.timer * fps) % len(frames)] if self.moving else frames[0]
        if self.facing == "side" and not self.right_facing:
            frame = pygame.transform.flip(frame, True, False)
        return frame

    def draw(self, surface, camera_x, camera_y):
        left = round((self.x - camera_x) * ZOOM)
        top = round((self.y - camera_y) * ZOOM)
        area = pygame.Rect(left, top, round(self.width * ZOOM), round(self.height * ZOOM))
        image = self.image()
        surface.blit(image, (area.centerx - image.get_width() // 2, area.top))


def screen_position(column, row, camera_x, camera_y):
    return round((column * grid.CELL_WIDTH - camera_x) * ZOOM), round((row * grid.CELL_HEIGHT - camera_y) * ZOOM)


def draw_game_view(surface, camera_x, camera_y, font, stage, images, hero, show_grid=True):
    first_column, last_column, first_row, last_row = grid.visible_cell_range(camera_x, camera_y)
    for row in range(first_row, last_row):
        for column in range(first_column, last_column):
            surface.blit(images.get(stage.base[row][column]), screen_position(column, row, camera_x, camera_y))
    for item in stage.objects:  # 나무와 바위는 크기가 달라서 보이는 것만 골라 그린다
        if (item.column < last_column and item.column + item.width > first_column
                and item.row < last_row and item.row + item.height > first_row):
            image = images.get(item.image, item.width, item.height)
            surface.blit(image, screen_position(item.column, item.row, camera_x, camera_y))
    hero.draw(surface, camera_x, camera_y)
    if show_grid:
        lines = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
        vertical, horizontal = grid.grid_lines(camera_x, camera_y)
        for x in vertical:
            pygame.draw.line(lines, LINE_COLOR, (round(x * ZOOM), 0), (round(x * ZOOM), GAME_HEIGHT), 2)
        for y in horizontal:
            pygame.draw.line(lines, LINE_COLOR, (0, round(y * ZOOM)), (GAME_WIDTH, round(y * ZOOM)), 2)
        surface.blit(lines, (0, 0))


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("코드빌리지")
    font_path = pygame.font.match_font("malgungothic,notosanscjkkr,applegothic")
    font = pygame.font.Font(font_path, 19)
    title_font = pygame.font.Font(font_path, 34)
    stage = build_stage1_map(grid.MAP_COLUMNS, grid.MAP_ROWS)
    images = TileImages()
    hero = Hero()
    show_grid = True
    game_view = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
    block_view = pygame.Surface(BLOCK_PANEL_SIZE)
    blocks = BlockDemo()
    clock = pygame.time.Clock()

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
                elif event.key == pygame.K_g:
                    show_grid = not show_grid

        keys = pygame.key.get_pressed()
        hero.update(keys, seconds)
        hero_x, hero_y = hero.center()  # 화면은 주인공을 가운데에 두고 따라간다
        camera_x, camera_y = grid.clamp_camera(hero_x - grid.VIEW_WIDTH / 2, hero_y - grid.VIEW_HEIGHT / 2)

        draw_game_view(game_view, int(camera_x), int(camera_y), font, stage, images, hero, show_grid)
        blocks.draw(block_view, font, title_font)
        screen.fill((18, 25, 39))
        screen.blit(game_view, (0, 0))
        screen.blit(pygame.transform.smoothscale(block_view, PANEL_SIZE), (GAME_WIDTH, 0))
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
