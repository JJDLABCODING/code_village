"""길과 강처럼 이웃과 이어지는 타일을 고르는 규칙. 표준 라이브러리만 사용한다.

이웃 방향마다 비트를 하나씩 켜서 0~15 번호(mask)를 만든다.
    위(북) = 1, 오른쪽(동) = 2, 아래(남) = 4, 왼쪽(서) = 8
예) 위와 오른쪽에 이웃이 있으면 1 + 2 = 3 → road_03.png
"""

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8


def neighbor_mask(cells, column, row):
    """cells(길이나 강인 (열, 행) 집합)에서 (column, row) 셀의 이웃 연결 번호를 돌려준다."""
    mask = 0
    if (column, row - 1) in cells:
        mask |= NORTH
    if (column + 1, row) in cells:
        mask |= EAST
    if (column, row + 1) in cells:
        mask |= SOUTH
    if (column - 1, row) in cells:
        mask |= WEST
    return mask


def autotile_name(prefix, mask):
    """연결 번호에 맞는 타일 파일 이름. 예: autotile_name("road", 3) -> "road_03.png"."""
    return f"{prefix}_{mask:02d}.png"
