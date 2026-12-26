"""배경 셀 격자의 크기와 카메라(보이는 영역) 계산. 표준 라이브러리만 사용한다."""

MAP_COLUMNS = 100  # 배경 가로 셀 수
MAP_ROWS = 100  # 배경 세로 셀 수
CELL_WIDTH = 50  # 한 셀의 가로 픽셀
CELL_HEIGHT = 50  # 한 셀의 세로 픽셀
VIEW_COLUMNS = 11  # 게임 화면에 한 번에 보이는 가로 셀 수 (가운데 셀이 있도록 홀수)
VIEW_ROWS = 9  # 게임 화면에 한 번에 보이는 세로 셀 수 (홀수)

MAP_WIDTH = MAP_COLUMNS * CELL_WIDTH
MAP_HEIGHT = MAP_ROWS * CELL_HEIGHT
VIEW_WIDTH = VIEW_COLUMNS * CELL_WIDTH
VIEW_HEIGHT = VIEW_ROWS * CELL_HEIGHT


def initial_camera():
    """시작 카메라: 화면 가운데 셀이 맵 가운데 셀 (MAP_COLUMNS // 2, MAP_ROWS // 2)에 오도록 한다."""
    column = MAP_COLUMNS // 2 - VIEW_COLUMNS // 2
    row = MAP_ROWS // 2 - VIEW_ROWS // 2
    return clamp_camera(column * CELL_WIDTH, row * CELL_HEIGHT)


def center_cell(camera_x, camera_y):
    """화면 정중앙에 있는 셀의 (열, 행)을 돌려준다."""
    return (
        (camera_x + VIEW_WIDTH // 2) // CELL_WIDTH,
        (camera_y + VIEW_HEIGHT // 2) // CELL_HEIGHT,
    )


def clamp_camera(x, y):
    """카메라(화면 왼쪽 위의 배경 좌표)가 배경 밖으로 나가지 않게 한다."""
    return (
        max(0, min(x, MAP_WIDTH - VIEW_WIDTH)),
        max(0, min(y, MAP_HEIGHT - VIEW_HEIGHT)),
    )


def visible_cell_range(camera_x, camera_y):
    """화면에 (일부라도) 보이는 셀 범위를 (첫 열, 끝 열, 첫 행, 끝 행)으로 돌려준다. 끝은 포함하지 않는다."""
    first_column = camera_x // CELL_WIDTH
    first_row = camera_y // CELL_HEIGHT
    last_column = min(MAP_COLUMNS, (camera_x + VIEW_WIDTH - 1) // CELL_WIDTH + 1)
    last_row = min(MAP_ROWS, (camera_y + VIEW_HEIGHT - 1) // CELL_HEIGHT + 1)
    return first_column, last_column, first_row, last_row


def grid_lines(camera_x, camera_y):
    """화면 안에 그릴 격자선을 화면 좌표로 돌려준다: (세로선 x 목록, 가로선 y 목록)."""
    first_column, last_column, first_row, last_row = visible_cell_range(camera_x, camera_y)
    vertical = [column * CELL_WIDTH - camera_x for column in range(first_column, last_column + 1)]
    horizontal = [row * CELL_HEIGHT - camera_y for row in range(first_row, last_row + 1)]
    return vertical, horizontal


def hits_blocked_cell(x, y, width, height, blocked, rects=None):
    """맵 좌표의 사각형(x, y, width, height)이 막힌 셀 (열, 행)이나 막힌 사각형과 겹치는지 알려준다.

    rects는 {셀: [(x, y, 가로, 세로), ...]} 모양이며, 나무 줄기처럼 셀의 일부만 막는 곳에 쓴다.
    """
    first_column, last_column = int(x // CELL_WIDTH), int((x + width - 1e-6) // CELL_WIDTH)
    first_row, last_row = int(y // CELL_HEIGHT), int((y + height - 1e-6) // CELL_HEIGHT)
    for column in range(first_column, last_column + 1):
        for row in range(first_row, last_row + 1):
            if (column, row) in blocked:
                return True
            for left, top, rect_width, rect_height in (rects or {}).get((column, row), ()):
                if x < left + rect_width and left < x + width and y < top + rect_height and top < y + height:
                    return True
    return False
