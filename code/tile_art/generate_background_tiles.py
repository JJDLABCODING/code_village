"""여러 스테이지에서 함께 쓰는 배경 타일(산속 마을 느낌)을 그려서 images/backgrounds/ 아래 종류별 폴더에 저장한다.

실행: python -B code/tile_art/generate_background_tiles.py   (Pillow 필요: python -m pip install pillow)

- 한 셀은 100x100px이다. 25x25칸의 '큰 픽셀'로 그린 뒤 4배로 키워서 도트 느낌을 낸다.
- 같은 시드(SEED)를 쓰므로 다시 실행해도 같은 그림이 나온다. 그림을 바꾸고 싶으면 SEED나 색을 바꾼다.
- 길(road)과 강(river)은 이웃 연결 번호(0~15)마다 한 장씩 만든다. 번호 규칙은 code/game/autotile.py 참고.
"""
import random
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code" / "game"))
from autotile import EAST, NORTH, SOUTH, WEST, autotile_name, neighbor_mask  # noqa: E402

OUT = ROOT / "images" / "backgrounds"
ART = 25  # 한 셀의 가로세로 '큰 픽셀' 수
SCALE = 4  # 큰 픽셀 하나의 실제 픽셀 수 (25 * 4 = 100px)
SEED = 1

# 색 (R, G, B)
GROUND = {"base": (226, 201, 144), "shade": (214, 187, 128), "dark": (202, 173, 114), "light": (236, 214, 162)}
GRASS = {"base": (112, 162, 80), "shade": (98, 146, 68), "light": (130, 180, 94), "blade": (70, 118, 52)}
STONE = {"light": (198, 198, 204), "mid": (152, 152, 160), "dark": (110, 110, 122), "line": (72, 72, 86)}
ROAD = {"base": (176, 140, 96), "shade": (166, 128, 86), "light": (188, 152, 106), "edge": (126, 92, 60)}
WATER = {"base": (78, 142, 200), "shade": (66, 126, 186), "ripple": (150, 206, 236), "edge": (48, 100, 158)}
BANK = (186, 154, 100)
WOOD = {"plank": (160, 116, 70), "plank2": (142, 100, 60), "rail": (96, 66, 40), "line": (62, 42, 28)}
PINE = {"light": (84, 150, 84), "mid": (58, 118, 66), "dark": (40, 88, 58), "line": (24, 58, 40)}
BROAD = {"light": (122, 180, 86), "mid": (88, 148, 66), "dark": (58, 110, 56), "line": (32, 76, 44)}
TRUNK = {"mid": (116, 76, 46), "dark": (84, 54, 34), "line": (50, 34, 24)}


def rgba(color, alpha=255):
    return color + (alpha,)


def new_image(width=ART, height=ART, fill=(0, 0, 0, 0)):
    return Image.new("RGBA", (width, height), fill)


def save(image, folder, name):
    folder_path = OUT / folder
    folder_path.mkdir(parents=True, exist_ok=True)
    big = image.resize((image.width * SCALE, image.height * SCALE), Image.NEAREST)
    big.save(folder_path / name)


def ellipse_points(cx, cy, rx, ry):
    """중심 (cx, cy)와 반지름 (rx, ry) 타원 안에 드는 큰 픽셀 좌표 집합."""
    points = set()
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1:
                points.add((x, y))
    return points


def put(image, x, y, color):
    if 0 <= x < image.width and 0 <= y < image.height:
        image.putpixel((x, y), color)


# ---------- 바닥, 풀 ----------

def make_ground(rng, width=ART, height=ART):
    image = new_image(width, height, rgba(GROUND["base"]))
    for y in range(height):
        for x in range(width):
            roll = rng.random()
            if roll < 0.10:
                image.putpixel((x, y), rgba(GROUND["shade"]))
            elif roll < 0.15:
                image.putpixel((x, y), rgba(GROUND["dark"]))
            elif roll < 0.19:
                image.putpixel((x, y), rgba(GROUND["light"]))
    return image


def make_grass(rng):
    image = new_image(fill=rgba(GRASS["base"]))
    for y in range(ART):
        for x in range(ART):
            roll = rng.random()
            if roll < 0.12:
                image.putpixel((x, y), rgba(GRASS["shade"]))
            elif roll < 0.18:
                image.putpixel((x, y), rgba(GRASS["light"]))
    for _ in range(6):  # 짧은 풀잎 표시
        x, y = rng.randrange(1, ART - 1), rng.randrange(2, ART)
        put(image, x, y, rgba(GRASS["blade"]))
        put(image, x, y - 1, rgba(GRASS["blade"]))
    return image


def draw_tuft(image, x, y, rng):
    """(x, y)를 뿌리로 하는 풀 한 포기."""
    for offset in (-2, 0, 2):
        height = rng.randint(2, 4)
        for step in range(height):
            color = GRASS["blade"] if (offset + step) % 2 == 0 else GRASS["light"]
            put(image, x + offset, y - step, rgba(color))
    put(image, x - 1, y, rgba(GRASS["blade"]))
    put(image, x + 1, y, rgba(GRASS["blade"]))


def make_tufts(rng, flowers=False):
    image = new_image()
    spots = [(6, 9), (17, 14), (9, 21)] if not flowers else [(7, 11), (17, 20)]
    for x, y in spots:
        draw_tuft(image, x + rng.randint(-1, 1), y + rng.randint(-1, 1), rng)
    if flowers:
        for cx, cy in [(12, 7), (19, 12), (4, 18), (14, 22)]:
            petal = rng.choice([(246, 246, 246), (240, 120, 150), (250, 214, 72)])
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                put(image, cx + dx, cy + dy, rgba(petal))
            put(image, cx, cy, rgba((255, 200, 50)))
    return image


# ---------- 돌 ----------

def draw_stone(image, cx, cy, rx, ry, rng, shadow=True):
    """타원 모양 돌멩이. 왼쪽 위에서 빛이 오는 모양으로 3단계 명암과 윤곽선을 그린다."""
    points = ellipse_points(cx, cy, rx, ry)
    if shadow:
        for x, y in ellipse_points(cx + 1, cy + 1.5, rx, ry) - points:
            if not (0 <= x < image.width and 0 <= y < image.height):
                continue
            red, green, blue, alpha = image.getpixel((x, y))
            if alpha == 255:
                image.putpixel((x, y), (int(red * 0.82), int(green * 0.82), int(blue * 0.82), 255))
            else:
                image.putpixel((x, y), (0, 0, 0, 60))
    for x, y in points:
        edge = any(n not in points for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
        if edge:
            color = STONE["line"]
        else:
            light = -(x + 0.5 - cx) / rx * 0.5 - (y + 0.5 - cy) / ry * 0.8 + rng.uniform(-0.15, 0.15)
            color = STONE["light"] if light > 0.35 else STONE["dark"] if light < -0.25 else STONE["mid"]
        put(image, x, y, rgba(color))


def make_ground_with_stones(rng, count):
    image = make_ground(rng)
    spots = [(8, 8), (17, 16), (7, 19)]
    rng.shuffle(spots)
    for x, y in spots[:count]:
        draw_stone(image, x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), rng.uniform(2.5, 4.0), rng.uniform(2.0, 3.0), rng)
    return image


def make_small_rocks(rng):
    image = new_image()
    draw_stone(image, 12, 14, 6.5, 4.5, rng)
    draw_stone(image, 19, 18, 3.2, 2.4, rng)
    return image


def make_large_rock(rng):
    image = new_image(ART * 2, ART * 2)
    draw_stone(image, 26, 32, 18, 12, rng)
    draw_stone(image, 13, 36, 8, 6, rng)
    draw_stone(image, 40, 38, 7, 5, rng)
    draw_stone(image, 28, 21, 11, 8, rng)
    for _ in range(40):  # 윗면에 이끼
        x, y = rng.randrange(14, 40), rng.randrange(14, 30)
        if image.getpixel((x, y))[:3] == STONE["light"]:
            image.putpixel((x, y), rgba((96, 150, 70)))
    return image


def make_rock_wall(rng):
    """산 바위벽 바닥. 가장자리에서 이어 붙여도 끊기지 않도록 돌을 반대편에도 그린다."""
    image = new_image(fill=rgba((88, 88, 102)))
    for gy in range(3):
        for gx in range(3):
            cx = gx * 8.4 + 4 + rng.uniform(-1, 1)
            cy = gy * 8.4 + 4 + rng.uniform(-1, 1)
            for dx in (-ART, 0, ART):
                for dy in (-ART, 0, ART):
                    draw_stone(image, cx + dx, cy + dy, rng.uniform(3.4, 4.2), rng.uniform(3.2, 3.8), rng, shadow=False)
    return image


# ---------- 물 ----------

def make_water(rng):
    image = new_image(fill=rgba(WATER["base"]))
    for y in range(ART):
        for x in range(ART):
            if rng.random() < 0.12:
                image.putpixel((x, y), rgba(WATER["shade"]))
    for _ in range(6):
        x, y = rng.randrange(0, ART - 4), rng.randrange(1, ART - 1)
        for step in range(rng.randint(2, 4)):
            put(image, x + step, y, rgba(WATER["ripple"]))
    return image


# ---------- 길, 강 (이웃 연결 타일) ----------

def connected_shape(mask, half):
    """연결 번호 mask에 맞는 길/강 모양. 타일 밖 1칸(-1과 ART)까지 이어지는 부분을 포함한다."""
    low = ART // 2 - half
    high = ART // 2 + half
    points = {(x, y) for x in range(low, high + 1) for y in range(low, high + 1)}
    for x in range(low, high + 1):
        if mask & NORTH:
            points |= {(x, y) for y in range(-1, low)}
        if mask & SOUTH:
            points |= {(x, y) for y in range(high + 1, ART + 1)}
    for y in range(low, high + 1):
        if mask & WEST:
            points |= {(x, y) for x in range(-1, low)}
        if mask & EAST:
            points |= {(x, y) for x in range(high + 1, ART + 1)}
    roundness = half // 2 + 1  # 이어지지 않는 두 방향이 만나는 모서리는 둥글게 깎는다
    corners = (
        (NORTH | WEST, low, low, 1, 1),
        (NORTH | EAST, high, low, -1, 1),
        (SOUTH | WEST, low, high, 1, -1),
        (SOUTH | EAST, high, high, -1, -1),
    )
    for sides, corner_x, corner_y, step_x, step_y in corners:
        if not mask & sides:
            for dx in range(roundness):
                for dy in range(roundness):
                    if dx + dy < roundness:
                        points.discard((corner_x + dx * step_x, corner_y + dy * step_y))
    return points


def make_road(rng, mask):
    image = make_ground(rng)
    shape = connected_shape(mask, 5)
    for x, y in shape:
        if not (0 <= x < ART and 0 <= y < ART):
            continue
        edge = any(n not in shape for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
        roll = rng.random()
        if edge:
            color = ROAD["edge"]
        elif roll < 0.10:
            color = ROAD["shade"]
        elif roll < 0.15:
            color = ROAD["light"]
        elif roll < 0.18:
            color = (150, 122, 92)  # 자갈
        else:
            color = ROAD["base"]
        image.putpixel((x, y), rgba(color))
    return image


def make_river(rng, mask):
    image = make_ground(rng)
    shape = connected_shape(mask, 6)
    for x, y in shape:  # 물가: 물 바깥쪽 한 칸을 젖은 흙으로
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) not in shape:
                put(image, nx, ny, rgba(BANK))
    water = make_water(rng)
    for x, y in shape:
        if not (0 <= x < ART and 0 <= y < ART):
            continue
        edge = any(n not in shape for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
        image.putpixel((x, y), rgba(WATER["edge"]) if edge else water.getpixel((x, y)))
    return image


def make_bridge(rng, river_mask):
    """강 위의 다리. river_mask가 동서(10)면 남북으로, 남북(5)이면 동서로 걸친다."""
    image = make_river(rng, river_mask)
    across_vertical = river_mask == (EAST | WEST)
    low, high = ART // 2 - 4, ART // 2 + 4
    for along in range(ART):
        for across in range(low, high + 1):
            x, y = (across, along) if across_vertical else (along, across)
            if across in (low, high):
                color = WOOD["rail"]
            elif along in (0, ART - 1):
                color = WOOD["line"]
            else:
                color = WOOD["plank"] if along % 3 else WOOD["plank2"]
            image.putpixel((x, y), rgba(color))
    return image


# ---------- 나무 ----------

def outline_sprite(sprite, line_color):
    """완전히 불투명한 픽셀 중 투명한 이웃이 있는 것을 윤곽선 색으로 바꾼다."""
    source = sprite.copy()
    for y in range(source.height):
        for x in range(source.width):
            if source.getpixel((x, y))[3] != 255:
                continue
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < source.width and 0 <= ny < source.height and source.getpixel((nx, ny))[3] == 0:
                    sprite.putpixel((x, y), rgba(line_color))
                    break


def finish_tree(sprite, width, height):
    """그림자를 깔고 그 위에 나무를 올린다."""
    shadow = new_image(width, height)
    for x, y in ellipse_points(width / 2, height - 3, width * 0.32, 2.6):
        put(shadow, x, y, (0, 0, 0, 70))
    shadow.alpha_composite(sprite)
    return shadow


def draw_trunk(sprite, center_x, top, bottom, trunk_width):
    left = int(center_x - trunk_width / 2)
    for y in range(top, bottom + 1):
        for x in range(left, left + trunk_width):
            put(sprite, x, y, rgba(TRUNK["dark"] if x == left + trunk_width - 1 else TRUNK["mid"]))
    outline_sprite(sprite, TRUNK["line"])


def make_pine(cells_wide, cells_high, rng):
    width, height = cells_wide * ART, cells_high * ART
    sprite = new_image(width, height)
    trunk_width = 3 if cells_wide == 1 else 5
    trunk_height = max(3, height // 10)
    trunk_bottom = height - 5
    trunk_top = trunk_bottom - trunk_height + 1
    draw_trunk(sprite, width / 2, trunk_top, trunk_bottom, trunk_width)
    layers = {(1, 1): 3, (1, 2): 4, (2, 2): 4, (2, 3): 5}[(cells_wide, cells_high)]
    canopy_top, canopy_bottom = 1, trunk_top + 1
    canopy_height = canopy_bottom - canopy_top + 1
    layer_height = int(canopy_height / layers * 1.9)
    max_half = width / 2 - 1
    for index in range(layers):
        top = canopy_top + round(index * (canopy_height - layer_height) / (layers - 1))
        half_bottom = max_half * (0.5 + 0.5 * (index + 1) / layers)
        for row in range(layer_height):
            half = max(0.8, half_bottom * (row + 1) / layer_height)
            for x in range(int(width / 2 - half), int(width / 2 + half) + 1):
                if not (width / 2 - half <= x + 0.5 <= width / 2 + half):
                    continue
                t = (x + 0.5 - width / 2) / half
                color = PINE["light"] if t < -0.3 else PINE["dark"] if t > 0.3 else PINE["mid"]
                if row >= layer_height - 2:  # 층 아래쪽은 어둡게
                    color = PINE["dark"] if color != PINE["dark"] else PINE["line"]
                if rng.random() < 0.06:
                    color = PINE["mid"]
                put(sprite, x, top + row, rgba(color))
    outline_sprite(sprite, PINE["line"])
    return finish_tree(sprite, width, height)


BROAD_SHAPES = {  # (칸 수 가로, 세로): (덩어리 (cx, cy, rx, ry) 목록, 줄기 두께, 줄기 위쪽 y)
    (1, 1): ([(12, 11, 9, 8), (7, 13, 6, 5), (17, 13, 6, 5)], 3, 17),
    (1, 2): ([(12, 15, 9, 12), (8, 25, 6, 8), (17, 25, 6, 8), (12, 9, 7, 7)], 3, 30),
    (2, 2): ([(25, 20, 19, 16), (13, 26, 10, 9), (37, 26, 10, 9), (25, 12, 12, 9)], 5, 34),
    (2, 3): ([(25, 28, 20, 22), (14, 42, 10, 13), (36, 42, 10, 13), (25, 14, 14, 11)], 6, 52),
}


def make_broadleaf(cells_wide, cells_high, rng):
    width, height = cells_wide * ART, cells_high * ART
    sprite = new_image(width, height)
    lumps, trunk_width, trunk_top = BROAD_SHAPES[(cells_wide, cells_high)]
    draw_trunk(sprite, width / 2, trunk_top, height - 5, trunk_width)
    leaf = new_image(width, height)
    for cx, cy, rx, ry in lumps:
        for x, y in ellipse_points(cx, cy, rx, ry):
            light = -(x + 0.5 - cx) / rx * 0.5 - (y + 0.5 - cy) / ry * 0.7 + rng.uniform(-0.2, 0.2)
            color = BROAD["light"] if light > 0.3 else BROAD["dark"] if light < -0.3 else BROAD["mid"]
            put(leaf, x, y, rgba(color))
    outline_sprite(leaf, BROAD["line"])
    sprite.alpha_composite(leaf)
    return finish_tree(sprite, width, height)


# ---------- 전체 만들기 ----------

def build_all():
    rng = random.Random(SEED)
    for number in range(1, 5):
        save(make_ground(rng), "ground", f"ground_{number:02d}.png")
    for number, count in enumerate((1, 2, 3), start=1):
        save(make_ground_with_stones(rng, count), "ground", f"ground_stone_{number:02d}.png")
    for number in range(1, 4):
        save(make_grass(rng), "grass", f"grass_{number:02d}.png")
        save(make_tufts(rng), "grass", f"grass_tuft_{number:02d}.png")
    for number in range(1, 3):
        save(make_tufts(rng, flowers=True), "grass", f"grass_flowers_{number:02d}.png")
        save(make_small_rocks(rng), "rocks", f"rock_small_{number:02d}.png")
        save(make_rock_wall(rng), "rocks", f"rock_wall_{number:02d}.png")
        save(make_water(rng), "water", f"water_full_{number:02d}.png")
    save(make_large_rock(rng), "rocks", "rock_large_2x2.png")
    for mask in range(16):
        save(make_road(rng, mask), "roads", autotile_name("road", mask))
        save(make_river(rng, mask), "water", autotile_name("river", mask))
    save(make_bridge(rng, EAST | WEST), "water", "bridge_vertical.png")
    save(make_bridge(rng, NORTH | SOUTH), "water", "bridge_horizontal.png")
    for cells_wide, cells_high in sorted(BROAD_SHAPES):
        size = f"{cells_wide}x{cells_high}"
        save(make_pine(cells_wide, cells_high, rng), "trees", f"tree_pine_{size}.png")
        save(make_broadleaf(cells_wide, cells_high, rng), "trees", f"tree_broadleaf_{size}.png")


def load(folder, name):
    return Image.open(OUT / folder / name).convert("RGBA")


def build_preview():
    """모든 타일이 어울리는지 보는 16x11셀 샘플 마을 그림(tile_preview.png)."""
    rng = random.Random(SEED + 1)
    columns, rows = 16, 11
    road = {(x, 6) for x in range(columns)} | {(4, y) for y in range(6, rows)} | {(11, y) for y in range(0, 7)}
    river = {(8, y) for y in range(rows)}
    grass = {(x, y) for x in range(0, 4) for y in range(8, rows)} | {(x, y) for x in range(13, 16) for y in range(8, rows)}
    rock_wall = {(x, 0) for x in range(0, 7)} | {(x, 1) for x in range(0, 3)}
    canvas = Image.new("RGBA", (columns * 100, rows * 100))
    for row in range(rows):
        for column in range(columns):
            cell = (column, row)
            if cell in river and cell in road:
                tile = "water", "bridge_horizontal.png"
            elif cell in river:
                tile = "water", autotile_name("river", neighbor_mask(river, column, row))
            elif cell in road:
                tile = "roads", autotile_name("road", neighbor_mask(road, column, row))
            elif cell in rock_wall:
                tile = "rocks", f"rock_wall_{rng.randint(1, 2):02d}.png"
            elif cell in grass:
                tile = "grass", f"grass_{rng.randint(1, 3):02d}.png"
            else:
                name = f"ground_stone_{rng.randint(1, 3):02d}.png" if rng.random() < 0.1 else f"ground_{rng.randint(1, 4):02d}.png"
                tile = "ground", name
            canvas.alpha_composite(load(*tile), (column * 100, row * 100))
    objects = [  # (폴더, 파일, 왼쪽 위 열, 행)
        ("trees", "tree_broadleaf_2x2.png", 1, 2), ("trees", "tree_pine_2x3.png", 5, 2),
        ("trees", "tree_pine_1x2.png", 9, 3), ("trees", "tree_broadleaf_1x1.png", 10, 4),
        ("trees", "tree_pine_2x2.png", 13, 1), ("trees", "tree_broadleaf_1x2.png", 7, 8),
        ("trees", "tree_pine_1x1.png", 2, 7), ("rocks", "rock_large_2x2.png", 13, 4),
        ("rocks", "rock_small_01.png", 6, 5), ("rocks", "rock_small_02.png", 12, 7),
        ("grass", "grass_flowers_01.png", 10, 8), ("grass", "grass_tuft_02.png", 9, 9),
        ("grass", "grass_flowers_02.png", 1, 9), ("grass", "grass_tuft_01.png", 14, 9),
    ]
    for folder, name, column, row in sorted(objects, key=lambda item: item[3]):
        sprite = load(folder, name)
        canvas.alpha_composite(sprite, (column * 100, row * 100 + 100 - sprite.height if sprite.height > 100 else row * 100))
    canvas.save(OUT / "tile_preview.png")


if __name__ == "__main__":
    build_all()
    build_preview()
    print(f"{sum(1 for _ in OUT.rglob('*.png'))}개 이미지를 {OUT}에 저장했습니다.")
