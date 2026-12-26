"""스테이지 1(산속 마을) 맵 데이터를 만든다. 표준 라이브러리만 사용한다.

가장자리는 산(바위벽), 서쪽에는 위아래로 흐르는 강, 가운데에는 빈 광장이 있다.
길은 구불구불한 짧은 가닥 몇 개가 끊겼다 이어졌다 하며, 하나는 다리로 강을 건넌다.
산 쪽에는 큰 나무가 빽빽하고 마을 쪽에는 작은 나무가 드문드문 선다.
같은 seed로는 항상 같은 맵이 나온다. 그림 파일은 images/backgrounds/ 아래 경로 문자열로 가리킨다. 타일 그림은 다른 스테이지도 함께 쓴다.
"""
import random
from dataclasses import dataclass, field

from autotile import EAST, NORTH, SOUTH, WEST, autotile_name, neighbor_mask

TREE_SIZES = ((1, 1), (1, 2), (2, 2), (2, 3))  # (가로 셀, 세로 셀) = 1, 2, 4, 6셀
PLAZA_HALF_WIDTH = 6  # 가운데 광장(나무와 바위를 두지 않는 곳)의 반지름
PLAZA_HALF_HEIGHT = 5
CELL_PIXELS = 50  # 한 셀의 맵 픽셀 (world_grid.CELL_WIDTH와 같다)
TRUNK_WIDTH = 16  # 나무 줄기 충돌 상자의 가로 (줄기는 나무 그림 가운데 아래에 있다)
TRUNK_HEIGHT = 24
TRUNK_BOTTOM = 6  # 나무 맨 아래에서 줄기 상자까지 띄우는 거리
LAYER_GROUND_DECORATION = 0  # 풀포기, 꽃: 바닥 바로 위
LAYER_STANDING = 1  # 나무, 바위: 아래쪽 줄이 큰 것부터 나중에 그린다


@dataclass(frozen=True)
class MapObject:
    image: str  # stage1 폴더 기준 경로. 예: "trees/tree_pine_2x2.png"
    column: int  # 왼쪽 위 셀의 열
    row: int
    width: int  # 차지하는 가로 셀 수
    height: int
    layer: int = LAYER_STANDING

    def is_tree(self):
        return self.image.startswith("trees/")

    def cells(self):
        return {(self.column + dc, self.row + dr) for dc in range(self.width) for dr in range(self.height)}


@dataclass
class Stage1Map:
    columns: int
    rows: int
    base: list  # base[row][column] = 바닥 그림 경로
    objects: list  # 그리는 순서대로 정렬된 MapObject 목록
    roads: set = field(default_factory=set)
    river: set = field(default_factory=set)
    walls: set = field(default_factory=set)
    grass: set = field(default_factory=set)
    plaza: set = field(default_factory=set)

    def blocked_cells(self):
        """주인공이 지나갈 수 없는 셀: 바위, 산(바위벽), 다리가 아닌 강. 나무는 줄기만 막으므로 여기에 넣지 않는다."""
        rocks = set().union(*(item.cells() for item in self.objects if item.layer == LAYER_STANDING and not item.is_tree()))
        return rocks | self.walls | (self.river - self.roads)

    def trunk_rects(self):
        """나무 줄기만 막는다. 가지 부분은 지나갈 수 있다. {셀: [(x, y, 가로, 세로), ...]} (맵 픽셀)."""
        rects = {}
        for item in self.objects:
            if not item.is_tree():
                continue
            center_x = (item.column + item.width / 2) * CELL_PIXELS
            bottom = (item.row + item.height) * CELL_PIXELS
            rect = (center_x - TRUNK_WIDTH / 2, bottom - TRUNK_BOTTOM - TRUNK_HEIGHT, TRUNK_WIDTH, TRUNK_HEIGHT)
            for column in range(int(rect[0] // CELL_PIXELS), int((rect[0] + rect[2]) // CELL_PIXELS) + 1):
                for row in range(int(rect[1] // CELL_PIXELS), int((rect[1] + rect[3]) // CELL_PIXELS) + 1):
                    rects.setdefault((column, row), []).append(rect)
        return rects


def _thickness(length, rng, low=3, high=7):
    value = rng.randint(low, high)
    result = []
    for _ in range(length):
        value = min(high, max(low, value + rng.choice((-1, 0, 0, 0, 1))))
        result.append(value)
    return result


def _mountain_walls(columns, rows, rng):
    top, bottom = _thickness(columns, rng), _thickness(columns, rng)
    left, right = _thickness(rows, rng), _thickness(rows, rng)
    return {
        (c, r)
        for c in range(columns)
        for r in range(rows)
        if r < top[c] or r >= rows - bottom[c] or c < left[r] or c >= columns - right[r]
    }


def _river(columns, rows, rng, bridge_row):
    """위에서 아래로 굽이쳐 흐르는 강. 다리 근처는 곧게 흘러 다리를 놓을 수 있다."""
    column = columns // 4 + 2
    low, high = columns // 4 - 3, columns // 4 + 7
    cells = set()
    rows_since_bend = 0
    for row in range(rows):
        before = column
        rows_since_bend += 1
        if abs(row - bridge_row) > 4 and rows_since_bend >= 4 and rng.random() < 0.4:  # 꺾임 사이에 간격을 둔다
            column = min(high, max(low, column + rng.choice((-1, 1))))
            rows_since_bend = 0
        cells.add((before, row))
        cells.add((column, row))  # 옆으로 꺾일 때 같은 줄의 두 칸이 이어진다
    return cells


DIRECTIONS = ((1, 0), (0, 1), (-1, 0), (0, -1))  # 동, 남, 서, 북


def _next_cell(cell, heading, rng, roads, path, blocked):
    """구불구불 이어질 다음 칸과 방향. 막혔거나 다른 길에 붙게 되면 None을 돌려준다."""
    turned = (heading + rng.choice((1, 3))) % 4
    options = (turned, heading) if rng.random() < 0.3 else (heading, turned)
    for option in options:
        dx, dy = DIRECTIONS[option]
        candidate = (cell[0] + dx, cell[1] + dy)
        sides = ((candidate[0] + ax, candidate[1] + ay) for ax, ay in DIRECTIONS)
        if candidate in blocked or candidate in path:
            continue
        if any(side in roads or (side in path and side != cell) for side in sides):
            continue  # 이미 있는 길에 붙으면 길이 뭉치므로 건너뛴다
        return candidate, option
    return None


def _meander(start, heading, length, rng, roads, blocked):
    """start에서 시작하는 구불구불한 짧은 길 한 가닥. 막히면 거기서 끊긴다."""
    path = []
    cell = start
    for _ in range(length):
        path.append(cell)
        step = _next_cell(cell, heading, rng, roads, path, blocked)
        if step is None:
            break
        cell, heading = step
    return path


def _roads(columns, rows, rng, center, river, blocked):
    """짧은 길 여러 가닥: 광장에서 뻗는 길 3개, 강을 건너는 길 1개, 마을 안쪽에 흩어진 길 몇 개."""
    center_column, center_row = center
    roads = set()

    crossing_column = next(c for c, r in sorted(river) if r == center_row)  # 다리 놓을 곳은 강이 곧게 흐른다
    roads |= {(c, center_row) for c in range(crossing_column - 5, crossing_column + 6)}
    for start, heading in (((crossing_column + 6, center_row), 0), ((crossing_column - 6, center_row), 2)):
        roads |= set(_meander(start, heading, rng.randint(5, 9), rng, roads, blocked))

    plaza_starts = (
        ((center_column + PLAZA_HALF_WIDTH + 1, center_row), 0, 14),
        ((center_column - PLAZA_HALF_WIDTH - 1, center_row), 2, 9),
        ((center_column + 2, center_row + PLAZA_HALF_HEIGHT + 1), 1, 12),
    )
    for start, heading, length in plaza_starts:
        roads |= set(_meander(start, heading, length, rng, roads, blocked))

    for _ in range(80):
        if len(roads) > 150:
            break
        start = (rng.randrange(12, columns - 12), rng.randrange(12, rows - 12))
        heading = rng.randrange(4)
        if start in blocked or start in roads:
            continue
        path = _meander(start, heading, rng.randint(5, 12), rng, roads, blocked)
        if len(path) >= 4:
            roads |= set(path)
    return roads


def _blob(rng, center_column, center_row):
    radius_x, radius_y = rng.randint(3, 6), rng.randint(3, 5)
    return {
        (c, r)
        for c in range(center_column - radius_x, center_column + radius_x + 1)
        for r in range(center_row - radius_y, center_row + radius_y + 1)
        if ((c - center_column) / radius_x) ** 2 + ((r - center_row) / radius_y) ** 2 <= 1
    }


def _base_image(cell, rng, stage):
    if cell in stage.river:
        if cell in stage.roads:
            return "water/bridge_horizontal.png"
        return "water/" + autotile_name("river", neighbor_mask(stage.river, *cell))
    if cell in stage.roads:
        return "roads/" + autotile_name("road", neighbor_mask(stage.roads, *cell))
    if cell in stage.walls:
        return f"rocks/rock_wall_{rng.randint(1, 2):02d}.png"
    if cell in stage.grass:
        return f"grass/grass_{rng.randint(1, 3):02d}.png"
    if rng.random() < 0.07:
        return f"ground/ground_stone_{rng.randint(1, 3):02d}.png"
    return f"ground/ground_{rng.randint(1, 4):02d}.png"


def _place_trees(stage, taken, rng):
    columns, rows = stage.columns, stage.rows
    trees = []
    for _ in range(columns * rows * 3):
        column, row = rng.randrange(columns), rng.randrange(rows)
        depth = min(column, row, columns - 1 - column, rows - 1 - row)  # 맵 가장자리에서 떨어진 정도
        if rng.random() > max(0.015, 0.95 - 0.04 * (depth - 6)):
            continue
        in_forest = depth < 20
        weights = (1, 2, 4, 4) if in_forest else (4, 3, 2, 1)
        width, height = rng.choices(TREE_SIZES, weights)[0]
        tree = MapObject(
            f"trees/tree_{'pine' if rng.random() < (0.75 if in_forest else 0.35) else 'broadleaf'}_{width}x{height}.png",
            column, row, width, height,
        )
        footprint = tree.cells()
        if footprint & taken or any(not (0 <= c < columns and 0 <= r < rows) for c, r in footprint):
            continue
        taken |= footprint
        trees.append(tree)
    return trees


def _place_large_rocks(stage, taken, rng):
    """큰 바위는 나무보다 먼저 놓아야 숲에 자리를 빼앗기지 않는다."""
    columns, rows = stage.columns, stage.rows
    rocks = []
    for _ in range(200):
        column, row = rng.randrange(12, columns - 14), rng.randrange(12, rows - 14)
        rock = MapObject("rocks/rock_large_2x2.png", column, row, 2, 2)
        if not rock.cells() & taken:
            taken |= rock.cells()
            rocks.append(rock)
            if len(rocks) == 14:
                break
    return rocks


def _place_small_rocks(stage, taken, rng):
    columns, rows = stage.columns, stage.rows
    rocks = []
    for _ in range(columns * rows // 60):
        cell = (rng.randrange(8, columns - 8), rng.randrange(8, rows - 8))
        if cell not in taken:
            taken.add(cell)
            rocks.append(MapObject(f"rocks/rock_small_{rng.randint(1, 2):02d}.png", cell[0], cell[1], 1, 1))
    return rocks


def _place_decorations(stage, taken, rng):
    decorations = []
    for row in range(stage.rows):
        for column in range(stage.columns):
            cell = (column, row)
            if cell in taken or cell in stage.walls or cell in stage.river or cell in stage.roads:
                continue
            roll = rng.random()
            if cell in stage.grass:
                name = f"grass_flowers_{rng.randint(1, 2):02d}" if roll < 0.12 else f"grass_tuft_{rng.randint(1, 3):02d}" if roll < 0.28 else None
            else:
                name = f"grass_tuft_{rng.randint(1, 3):02d}" if roll < 0.06 else None
            if name:
                decorations.append(MapObject(f"grass/{name}.png", column, row, 1, 1, LAYER_GROUND_DECORATION))
    return decorations


def build_stage1_map(columns=100, rows=100, seed=7):
    rng = random.Random(seed)
    center_column, center_row = columns // 2, rows // 2
    stage = Stage1Map(columns, rows, [], [])
    stage.river = _river(columns, rows, rng, center_row)
    raw_walls = _mountain_walls(columns, rows, rng)
    stage.plaza = {
        (c, r)
        for c in range(center_column - PLAZA_HALF_WIDTH, center_column + PLAZA_HALF_WIDTH + 1)
        for r in range(center_row - PLAZA_HALF_HEIGHT, center_row + PLAZA_HALF_HEIGHT + 1)
    }
    near = lambda cells: {(c + dc, r + dr) for c, r in cells for dc in (-1, 0, 1) for dr in (-1, 0, 1)}  # noqa: E731
    stage.roads = _roads(columns, rows, rng, (center_column, center_row), stage.river,
                         near(raw_walls) | near(stage.river) | stage.plaza)
    stage.walls = raw_walls - stage.river - stage.roads
    for _ in range(7):
        blob = _blob(rng, rng.randrange(14, columns - 14), rng.randrange(14, rows - 14))
        stage.grass |= blob - stage.walls - stage.river - stage.roads - stage.plaza
    stage.base = [[_base_image((c, r), rng, stage) for c in range(columns)] for r in range(rows)]

    path_margin = {
        (c + dc, r + dr) for c, r in stage.roads | stage.river for dc in (-1, 0, 1) for dr in (-1, 0, 1)
    }
    taken = stage.walls | stage.roads | stage.river | stage.plaza | path_margin
    rocks = _place_large_rocks(stage, taken, rng)
    trees = _place_trees(stage, taken, rng)
    rocks += _place_small_rocks(stage, taken, rng)
    standing_cells = set().union(*(item.cells() for item in trees + rocks)) if trees + rocks else set()
    decorations = _place_decorations(stage, standing_cells, rng)
    stage.objects = sorted(
        decorations + trees + rocks, key=lambda item: (item.layer, item.row + item.height, item.column)
    )
    return stage
