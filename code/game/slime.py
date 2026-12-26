"""슬라임(적)의 행동 규칙. 표준 라이브러리만 사용한다.

- 3~5초에 한 번, 위·아래·왼쪽·오른쪽 중 한 곳으로 1셀 움직인다.
- 주위 8방향 1셀 안에 주인공이 있으면 공격한다(준비 -> 튀어나가기 -> 쉬기). 따라오지는 않는다.
- 주인공에게 잡히면 10초 뒤 처음 있던 자리에 다시 나타난다.
"""
import math
import random

MOVE_INTERVAL = (3.0, 5.0)  # 움직이기까지 기다리는 시간(초)의 범위
MOVE_SECONDS = 0.9  # 1셀 이동에 걸리는 시간 (꿈틀꿈틀 기어간다)
WRIGGLES = 3  # 이동하는 동안 몸을 늘렸다 줄이는 횟수
WINDUP_SECONDS = 0.45  # 공격 준비(웅크리기). 이 동안 주인공이 피하면 맞지 않는다
LUNGE_SECONDS = 0.15  # 튀어나가는 시간. 시작할 때 주인공이 범위 안이면 맞는다
RECOVER_SECONDS = 0.5  # 공격 뒤 쉬는 시간
RESPAWN_SECONDS = 10.0
WANDER_RADIUS = 3  # 처음 자리에서 이 셀 수보다 멀리 가지 않는다
LUNGE_DISTANCE = 0.7  # 튀어나갈 때 움직이는 거리(셀)
DIRECTIONS = ((0, -1), (0, 1), (-1, 0), (1, 0))

IDLE, MOVE, WINDUP, LUNGE, RECOVER, DEAD = "idle", "move", "windup", "lunge", "recover", "dead"


def in_attack_range(slime_cell, hero_cell):
    """주위 8방향 1셀 안(자기 셀 포함)에 있으면 True."""
    return max(abs(slime_cell[0] - hero_cell[0]), abs(slime_cell[1] - hero_cell[1])) <= 1


class Slime:
    def __init__(self, cell, rng=None):
        self.rng = rng or random.Random()
        self.home = cell
        self.cell = cell
        self.target = cell  # 움직이는 동안 도착할 셀
        self.state = IDLE
        self.timer = 0.0  # 현재 상태에서 흐른 시간
        self.wait = self.rng.uniform(*MOVE_INTERVAL)  # 다음 움직임까지 남은 시간
        self.attack_direction = (0, 1)
        self.phase = self.rng.uniform(0, 6.28)  # 숨쉬는 동작이 서로 어긋나게 한다
        self.age = 0.0

    @property
    def alive(self):
        return self.state != DEAD

    def reserved_cells(self):
        """다른 슬라임이 들어오면 안 되는 셀(지금 셀과 가는 중인 셀)."""
        return {self.cell, self.target} if self.alive else set()

    def defeat(self):
        if self.alive:
            self.state, self.timer = DEAD, 0.0
            self.cell = self.target = self.home

    def update(self, seconds, hero_cell, is_free):
        """시간을 seconds초 흘린다. 이번에 주인공을 맞췄으면 True를 돌려준다.

        is_free(셀)은 그 셀로 들어갈 수 있는지 알려주는 함수다.
        """
        self.age += seconds
        self.timer += seconds
        if self.state == DEAD:
            if self.timer >= RESPAWN_SECONDS:
                self._enter(IDLE)
                self.wait = self.rng.uniform(*MOVE_INTERVAL)
            return False
        if self.state == IDLE:
            self.wait -= seconds
            if in_attack_range(self.cell, hero_cell):  # 따라오지 않고 자기 주위만 본다
                dx, dy = hero_cell[0] - self.cell[0], hero_cell[1] - self.cell[1]
                self.attack_direction = (_sign(dx), _sign(dy)) if (dx or dy) else (0, 1)
                self._enter(WINDUP)
            elif self.wait <= 0:
                self._start_move(is_free)
        elif self.state == MOVE:
            if self.timer >= MOVE_SECONDS:
                self.cell = self.target
                self._enter(IDLE)
        elif self.state == WINDUP:
            if self.timer >= WINDUP_SECONDS:
                self._enter(LUNGE)
                return in_attack_range(self.cell, hero_cell)
        elif self.state == LUNGE:
            if self.timer >= LUNGE_SECONDS:
                self._enter(RECOVER)
        elif self.state == RECOVER:
            if self.timer >= RECOVER_SECONDS:
                self._enter(IDLE)
        return False

    def _enter(self, state):
        self.state, self.timer = state, 0.0
        if state == IDLE and self.wait <= 0:
            self.wait = self.rng.uniform(*MOVE_INTERVAL)

    def _start_move(self, is_free):
        options = []
        for dc, dr in DIRECTIONS:
            cell = (self.cell[0] + dc, self.cell[1] + dr)
            near_home = max(abs(cell[0] - self.home[0]), abs(cell[1] - self.home[1])) <= WANDER_RADIUS
            if near_home and is_free(cell):
                options.append(cell)
        self.wait = self.rng.uniform(*MOVE_INTERVAL)
        if options:
            self.target = self.rng.choice(options)
            self._enter(MOVE)

    def position(self):
        """화면에 그릴 (열, 행) 위치. 움직이는 동안은 셀 사이를 부드럽게 이어 준다."""
        if self.state == MOVE:
            p = min(1.0, self.timer / MOVE_SECONDS)
            return (self.cell[0] + (self.target[0] - self.cell[0]) * p,
                    self.cell[1] + (self.target[1] - self.cell[1]) * p)
        return float(self.cell[0]), float(self.cell[1])

    def pose(self):
        """그림 모양: (가로 배율, 세로 배율, 가로 이동 셀, 세로 이동 셀, 위로 뜨는 셀)."""
        if self.state == MOVE:  # 땅에서 떨어지지 않고 몸을 늘렸다 줄이며 꿈틀꿈틀 기어간다
            p = min(1.0, self.timer / MOVE_SECONDS)
            wave = math.sin(2 * math.pi * WRIGGLES * p) * math.sin(math.pi * p)  # 처음과 끝은 부드럽게
            return 1.0 + 0.14 * wave, 1.0 - 0.14 * wave, 0.0, 0.0, 0.0
        dx, dy = self.attack_direction
        if self.state == WINDUP:  # 웅크리며 부르르 떤다
            p = min(1.0, self.timer / WINDUP_SECONDS)
            shake = 0.03 * math.sin(self.timer * 60)
            return 1.0 + 0.3 * p, 1.0 - 0.3 * p, shake, 0.0, 0.0
        if self.state == LUNGE:  # 늘어나며 주인공 쪽으로 튀어나간다
            p = min(1.0, self.timer / LUNGE_SECONDS)
            return 0.85, 1.2, dx * LUNGE_DISTANCE * p, dy * LUNGE_DISTANCE * p, 0.3 * math.sin(math.pi * p)  # 점프하듯 튀어나간다
        if self.state == RECOVER:  # 천천히 제자리로 돌아온다
            p = min(1.0, self.timer / RECOVER_SECONDS)
            return 1.0 + 0.2 * (1 - p), 1.0 - 0.2 * (1 - p), dx * LUNGE_DISTANCE * (1 - p), dy * LUNGE_DISTANCE * (1 - p), 0.0
        breathe = math.sin(self.age * 3 + self.phase)  # 가만히 있을 때 숨쉬기
        return 1.0 - 0.03 * breathe, 1.0 + 0.04 * breathe, 0.0, 0.0, 0.0


def _sign(value):
    return (value > 0) - (value < 0)


def spawn_slimes(count, columns, rows, is_free, excluded, rng):
    """맵 전체에 흩어 놓는다. excluded(예: 시작 광장)와 막힌 곳에는 놓지 않는다."""
    slimes, used = [], set()
    for _ in range(count * 50):
        cell = (rng.randrange(columns), rng.randrange(rows))
        if cell in used or cell in excluded or not is_free(cell):
            continue
        used.add(cell)
        slimes.append(Slime(cell, random.Random(rng.random())))
        if len(slimes) == count:
            break
    return slimes
