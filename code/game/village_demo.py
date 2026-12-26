"""코드빌리지 데모: 왼쪽은 스테이지 1(산속 마을) 게임 화면, 오른쪽은 블록 조립 화면.

W/A/S/D(상/좌/하/우)로 주인공을 움직이면 화면이 주인공을 따라가고, 마우스 커서 쪽(상하좌우)을 바라보고, 마우스 왼쪽 클릭으로 칼을 휘둘러 앞의 슬라임을 해치운다. 마우스로 블록을 끌어 조립한다.
G는 격자선 켜기/끄기, R은 블록 예제 초기화, Esc는 이동 취소다.
"""
import sys
from pathlib import Path

import math
import random

import pygame

# 블록 조립 화면(blocks_alex)을 그대로 가져다 쓴다.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "blocks_alex"))

import world_grid as grid  # noqa: E402
import slime as slime_rules  # noqa: E402
from stage1_map import LAYER_STANDING, build_stage1_map  # noqa: E402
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
HERO_SCALE = 1.2  # 주인공 그림의 크기 배율 (1.0이면 영역 한 셀 크기)
HERO_HITBOX = (30, 20)  # 발밑 충돌 상자(가로, 세로 맵 픽셀). 영역 아래쪽 가운데에 있어 머리는 나무에 살짝 겹쳐 보인다
MAX_STEP_SECONDS = 0.05  # 한 번에 움직이는 시간의 상한 (끊겨도 벽을 뚫지 않게)
SLIME_COUNT = 120  # 맵 전체에 퍼뜨리는 슬라임 수
SLIME_IMAGE = Path(__file__).resolve().parents[2] / "images" / "characters" / "slime" / "slime.png"
HERO_MAX_HP = 5
HERO_INVULNERABLE_SECONDS = 1.0  # 맞은 뒤 깜빡이며 다시 맞지 않는 시간
HERO_ATTACK_SECONDS = 0.3  # 칼을 휘두르는 시간 (마우스 왼쪽 클릭)
SWORD_LENGTH_CELLS = 0.5  # 칼 길이(셀). 주인공 키(약 1셀)보다 훨씬 작게
SWORD_THRUST_CELLS = 0.25  # 찌를 때 칼이 앞으로 더 나가는 거리(셀)
SWORD_SWING_DEGREES = 70  # 보는 방향을 가운데로 좌우 이만큼씩 휘두른다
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
        self.reset_position()
        self.facing = "down"
        self.timer = 0.0  # 걷는 동안 흐른 시간
        self.moving = False
        size = round(self.height * ZOOM * HERO_SCALE)  # 영역 높이 x 배율로 도트를 확대 (비율 유지)
        self.frames = {}
        for name, (file, fps) in HERO_SHEETS.items():
            sheet = pygame.image.load(HERO_FOLDER / file).convert_alpha()
            count = sheet.get_width() // sheet.get_height()
            cut = [sheet.subsurface((i * sheet.get_height(), 0, sheet.get_height(), sheet.get_height())) for i in range(count)]
            self.frames[name] = [pygame.transform.scale(f, (size, size)) for f in cut]
        self.right_facing = True
        self.hp = HERO_MAX_HP
        self.invulnerable = 0.0  # 남은 무적 시간
        self.attack_timer = 0.0  # 공격 효과가 남은 시간
        self.attack_style = "swing"

    def reset_position(self):
        # 시작 위치: 맵 가운데 셀 (50, 50)이 영역 가운데에 오도록 한다.
        self.x = (grid.MAP_COLUMNS // 2) * grid.CELL_WIDTH + grid.CELL_WIDTH / 2 - self.width / 2
        self.y = (grid.MAP_ROWS // 2) * grid.CELL_HEIGHT

    def hits(self, x, y, blocked, trunks=None):
        box_x = x + (self.width - HERO_HITBOX[0]) / 2
        box_y = y + self.height - HERO_HITBOX[1]
        return grid.hits_blocked_cell(box_x, box_y, HERO_HITBOX[0], HERO_HITBOX[1], blocked, trunks)

    def cell(self):
        """주인공이 서 있는 셀(발밑 충돌 상자의 가운데)."""
        return (int((self.x + self.width / 2) // grid.CELL_WIDTH),
                int((self.y + self.height - HERO_HITBOX[1] / 2) // grid.CELL_HEIGHT))

    def hurt(self):
        """슬라임에게 맞았다. 무적 시간 중에는 맞지 않는다."""
        if self.invulnerable <= 0:
            self.hp -= 1
            self.invulnerable = HERO_INVULNERABLE_SECONDS
            if self.hp <= 0:  # 쓰러지면 시작 위치에서 체력을 채워 다시 시작한다
                self.reset_position()
                self.hp = HERO_MAX_HP

    def look_at(self, map_x, map_y):
        """맵 좌표 (map_x, map_y)에 있는 마우스 쪽으로 위·아래·왼쪽·오른쪽 중 한 방향을 바라본다."""
        center_x, center_y = self.center()
        dx, dy = map_x - center_x, map_y - center_y
        if abs(dx) > abs(dy):
            self.facing, self.right_facing = "side", dx > 0
        else:
            self.facing = "down" if dy >= 0 else "up"

    def direction(self):
        """바라보는 방향의 (가로, 세로) 단위 값. 예: 오른쪽은 (1, 0)."""
        if self.facing == "side":
            return (1, 0) if self.right_facing else (-1, 0)
        return (0, 1) if self.facing == "down" else (0, -1)

    def attack_cells(self):
        """칼이 닿는 셀: 바라보는 쪽 바로 앞 3칸(앞, 앞의 양옆)."""
        column, row = self.cell()
        fx, fy = self.direction()
        return {(column + fx + k * fy, row + fy + k * fx) for k in (-1, 0, 1)}

    def attack(self, slimes):
        """바라보는 방향으로 칼을 휘둘러 앞의 슬라임을 해치운다."""
        if self.attack_timer <= 0:
            self.attack_timer = HERO_ATTACK_SECONDS
            self.attack_style = random.choice(("swing", "thrust"))  # 휘두르기와 찌르기를 무작위로 쓴다
            cells = self.attack_cells()
            for slime in slimes:
                if slime.alive and slime.cell in cells:
                    slime.defeat()

    def update(self, keys, seconds, blocked=frozenset(), trunks=None):
        self.invulnerable = max(0.0, self.invulnerable - seconds)
        self.attack_timer = max(0.0, self.attack_timer - seconds)
        dx = keys[pygame.K_d] - keys[pygame.K_a]
        dy = keys[pygame.K_s] - keys[pygame.K_w]
        self.moving = bool(dx or dy)
        if not self.moving:
            self.timer = 0.0
            return
        length = (dx * dx + dy * dy) ** 0.5  # 대각선도 같은 속도로 걷게 한다
        seconds = min(seconds, MAX_STEP_SECONDS)
        new_x = min(max(self.x + dx / length * HERO_SPEED * seconds, 0), grid.MAP_WIDTH - self.width)
        if not self.hits(new_x, self.y, blocked, trunks):  # 가로, 세로를 따로 확인해서 벽을 따라 미끄러진다
            self.x = new_x
        new_y = min(max(self.y + dy / length * HERO_SPEED * seconds, 0), grid.MAP_HEIGHT - self.height)
        if not self.hits(self.x, new_y, blocked, trunks):
            self.y = new_y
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
        blink = self.invulnerable > 0 and int(self.invulnerable * 10) % 2 == 0  # 맞은 뒤에는 깜빡인다
        sword_behind = self.facing == "up"  # 위를 볼 때 칼은 몸 뒤에 가려진다
        if self.attack_timer > 0 and sword_behind:
            self.draw_sword(surface, area)
        if not blink:
            image = self.image()
            surface.blit(image, (area.centerx - image.get_width() // 2, area.bottom - image.get_height()))  # 발 위치는 그대로 두고 위로 커진다
        if self.attack_timer > 0 and not sword_behind:
            self.draw_sword(surface, area)

    def draw_sword(self, surface, area):
        """허리에서 칼을 뽑아 바라보는 방향으로 휘두르거나 찌른다(칼 그림이 없어서 도형으로 그린다)."""
        progress = 1 - self.attack_timer / HERO_ATTACK_SECONDS
        fx, fy = self.direction()
        center = math.degrees(math.atan2(fy, fx))
        cell = grid.CELL_WIDTH * ZOOM
        reach = round(cell * SWORD_LENGTH_CELLS)
        origin = [area.centerx, area.bottom - round(self.height * ZOOM * 0.4)]
        if self.attack_style == "swing":  # 앞쪽 부채꼴로 휘두른다
            angle = math.radians(center - SWORD_SWING_DEGREES + 2 * SWORD_SWING_DEGREES * progress)
            trail = pygame.Surface(surface.get_size(), pygame.SRCALPHA)  # 칼이 지나간 자리의 반투명 궤적
            start = math.radians(center - SWORD_SWING_DEGREES)
            steps = [start + (angle - start) * i / 8 for i in range(9)]
            pygame.draw.polygon(trail, (255, 255, 255, 90), [tuple(origin)] + [
                (origin[0] + math.cos(a) * reach, origin[1] + math.sin(a) * reach) for a in steps])
            surface.blit(trail, (0, 0))
        else:  # 칼끝을 앞으로 곧게 내밀었다가 거둔다
            angle = math.radians(center)
            push = round(cell * SWORD_THRUST_CELLS * math.sin(math.pi * progress))
            origin[0] += fx * push
            origin[1] += fy * push

        def point(distance, side=0):  # 칼 방향으로 distance, 옆으로 side 만큼 떨어진 화면 좌표
            return (origin[0] + math.cos(angle) * distance - math.sin(angle) * side,
                    origin[1] + math.sin(angle) * distance + math.cos(angle) * side)

        pygame.draw.polygon(surface, (40, 40, 60), [point(4, -3), point(reach + 2, -3), point(reach + 6, 0), point(reach + 2, 3), point(4, 3)])  # 테두리
        pygame.draw.polygon(surface, (225, 235, 245), [point(7, -1.5), point(reach, -1.5), point(reach + 3, 0), point(reach, 1.5), point(7, 1.5)])  # 칼날
        pygame.draw.line(surface, (240, 190, 60), point(6, -5), point(6, 5), 3)  # 날밑
        pygame.draw.line(surface, (110, 70, 40), point(0, 0), point(5, 0), 3)  # 손잡이


class SlimePicture:
    """슬라임 그림 한 장을 불러 두고, 동작(찌그러짐, 튀어나감)에 맞게 늘이고 줄여 그린다."""

    def __init__(self):
        loaded = pygame.image.load(SLIME_IMAGE).convert_alpha()
        size = round(grid.CELL_WIDTH * ZOOM)
        self.base = pygame.transform.scale(loaded, (size, size))
        self.size = size

    def draw(self, surface, slime, camera_x, camera_y):
        column, row = slime.position()
        scale_x, scale_y, offset_x, offset_y, lift = slime.pose()
        width, height = max(1, round(self.size * scale_x)), max(1, round(self.size * scale_y))
        image = pygame.transform.scale(self.base, (width, height))
        center_x = (column + 0.5 + offset_x) * grid.CELL_WIDTH
        bottom = (row + 1 + offset_y - lift) * grid.CELL_HEIGHT
        surface.blit(image, (round((center_x - camera_x) * ZOOM - width / 2), round((bottom - camera_y) * ZOOM - height)))
        if slime.state == slime_rules.WINDUP:  # 공격 준비 표시
            pygame.draw.circle(surface, (230, 50, 50), (round((center_x - camera_x) * ZOOM), round((bottom - camera_y) * ZOOM - height - 10)), 6)


def draw_hearts(surface, hp):
    for i in range(HERO_MAX_HP):
        color = (230, 60, 70) if i < hp else (70, 70, 80)
        pygame.draw.circle(surface, (0, 0, 0), (24 + i * 30, 26), 13)
        pygame.draw.circle(surface, color, (24 + i * 30, 26), 11)


def screen_position(column, row, camera_x, camera_y):
    return round((column * grid.CELL_WIDTH - camera_x) * ZOOM), round((row * grid.CELL_HEIGHT - camera_y) * ZOOM)


def draw_game_view(surface, camera_x, camera_y, font, stage, images, hero, slimes=(), slime_picture=None, show_grid=True):
    first_column, last_column, first_row, last_row = grid.visible_cell_range(camera_x, camera_y)
    for row in range(first_row, last_row):
        for column in range(first_column, last_column):
            surface.blit(images.get(stage.base[row][column]), screen_position(column, row, camera_x, camera_y))
    in_front = []  # 주인공보다 아래쪽(앞)에 있어서 주인공을 가려야 하는 나무와 바위
    hero_feet = hero.y + hero.height
    for item in stage.objects:  # 나무와 바위는 크기가 달라서 보이는 것만 골라 그린다
        if (item.column < last_column and item.column + item.width > first_column
                and item.row < last_row and item.row + item.height > first_row):
            image = images.get(item.image, item.width, item.height)
            position = screen_position(item.column, item.row, camera_x, camera_y)
            surface.blit(image, position)
            if item.layer == LAYER_STANDING and (item.row + item.height) * grid.CELL_HEIGHT > hero_feet:
                in_front.append((image, position))
    if show_grid:
        lines = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
        vertical, horizontal = grid.grid_lines(camera_x, camera_y)
        for x in vertical:
            pygame.draw.line(lines, LINE_COLOR, (round(x * ZOOM), 0), (round(x * ZOOM), GAME_HEIGHT), 2)
        for y in horizontal:
            pygame.draw.line(lines, LINE_COLOR, (0, round(y * ZOOM)), (GAME_WIDTH, round(y * ZOOM)), 2)
        surface.blit(lines, (0, 0))
    visible = [m for m in slimes if m.alive and first_column - 1 <= m.cell[0] < last_column + 1
               and first_row - 1 <= m.cell[1] < last_row + 1]
    behind = [m for m in visible if (m.cell[1] + 1) * grid.CELL_HEIGHT <= hero_feet]  # 주인공보다 위쪽(뒤)
    for slime in sorted(behind, key=lambda m: m.cell[1]):
        slime_picture.draw(surface, slime, camera_x, camera_y)
    hero.draw(surface, camera_x, camera_y)  # 격자선 위에 주인공을 그린다
    for slime in sorted((m for m in visible if m not in behind), key=lambda m: m.cell[1]):
        slime_picture.draw(surface, slime, camera_x, camera_y)
    for image, position in in_front:  # 앞쪽 나무와 바위는 주인공 위에 다시 그린다
        surface.blit(image, position)
    draw_hearts(surface, hero.hp)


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
    slime_picture = SlimePicture()
    blocked = stage.blocked_cells()
    trunks = stage.trunk_rects()
    reserved = set()  # 슬라임들이 차지한 셀 (서로 겹치지 않게)

    def cell_is_free(cell):
        return (0 <= cell[0] < grid.MAP_COLUMNS and 0 <= cell[1] < grid.MAP_ROWS
                and cell not in blocked and cell not in trunks and cell not in reserved)

    slimes = slime_rules.spawn_slimes(SLIME_COUNT, grid.MAP_COLUMNS, grid.MAP_ROWS, cell_is_free,
                                      stage.plaza | stage.roads, random.Random(11))
    show_grid = True
    game_view = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
    block_view = pygame.Surface(BLOCK_PANEL_SIZE)
    blocks = BlockDemo()
    clock = pygame.time.Clock()

    def to_panel(position):
        # 화면 좌표를 줄이기 전 조립 화면의 좌표로 되돌린다.
        return round((position[0] - GAME_WIDTH) / BLOCK_SCALE), round(position[1] / BLOCK_SCALE)

    camera_x, camera_y = grid.clamp_camera(hero.center()[0] - grid.VIEW_WIDTH / 2, hero.center()[1] - grid.VIEW_HEIGHT / 2)
    running = True
    while running:
        seconds = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if event.pos[0] >= GAME_WIDTH:  # 블록 조립 영역에서는 블록을 잡고
                    blocks.start_drag(to_panel(event.pos))
                else:  # 게임 화면에서는 클릭한 쪽을 보고 칼로 공격한다
                    hero.look_at(camera_x + event.pos[0] / ZOOM, camera_y + event.pos[1] / ZOOM)
                    hero.attack(slimes)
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
        mouse_x, mouse_y = pygame.mouse.get_pos()
        if mouse_x < GAME_WIDTH:  # 마우스가 게임 화면 안에 있을 때만 그쪽을 바라본다
            hero.look_at(camera_x + mouse_x / ZOOM, camera_y + mouse_y / ZOOM)
        hero.update(keys, seconds, blocked, trunks)
        reserved.clear()
        for slime in slimes:
            reserved |= slime.reserved_cells()
        hero_cell = hero.cell()
        for slime in slimes:
            if slime.update(min(seconds, MAX_STEP_SECONDS), hero_cell, lambda c: c != hero_cell and cell_is_free(c)):
                hero.hurt()
        hero_x, hero_y = hero.center()  # 화면은 주인공을 가운데에 두고 따라간다
        camera_x, camera_y = grid.clamp_camera(hero_x - grid.VIEW_WIDTH / 2, hero_y - grid.VIEW_HEIGHT / 2)

        draw_game_view(game_view, int(camera_x), int(camera_y), font, stage, images, hero, slimes, slime_picture, show_grid)
        blocks.draw(block_view, font, title_font)
        screen.fill((18, 25, 39))
        screen.blit(game_view, (0, 0))
        screen.blit(pygame.transform.smoothscale(block_view, PANEL_SIZE), (GAME_WIDTH, 0))
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
