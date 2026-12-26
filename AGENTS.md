# 저장소 작업 지침

## 프로젝트 개요
- 중학생 2명과 코딩 선생님이 함께 만드는 코딩 교육용 마을 성장 게임이다.
- 원격 저장소: https://github.com/JJDLABCODING/code_village.git
- 기획의 원문은 `project_description.md`, 정리된 스토리 초안은 `story.md`에서 관리한다.
- 게임은 탑다운 시점이며, 화면 왼쪽은 게임 화면, 오른쪽은 블록 조립 영역으로 구성한다.
- 플레이어는 방향키와 마우스로 주인공을 조작하고, 주민의 행동은 직업별 블록 코딩으로 지정한다.

## 협업 규칙
- 사용자에게 설명할 때는 한국어를 기본으로 사용한다.
- 푸시 전 커밋 제목과 본문을 한국어로 작성하고 변경 내용과 이유를 구체적으로 설명한다.
- 중요한 사용자 지시와 반복해서 쓸 작업 명령이 생기거나 바뀌면, 작업을 마치기 전에 별도 요청 없이 이 파일(`AGENTS.md`)에 추가하거나 갱신한다. 비밀 정보와 일회성 실행 로그는 기록하지 않는다.
- 게임 개발 단계나 구현 상태가 달라지면 `project_description.md`의 게임 개발 진행 상황에 날짜와 변경 내용을 기록한다.
- 할 일이 생기면 `todo.md`의 해야 할 일에 추가하고, 완료한 일은 한 일로 옮긴다.
- 스토리는 확정된 설정이 아닌 초안이다. 새로운 제안과 확정된 요구사항을 구별한다.
- 학생들이 이해하고 수정할 수 있도록 작고 명확한 단위로 구현하고 설명한다.
- 원본 기획 문서를 임의로 덮어쓰지 않는다. 한국어 문서는 UTF-8로 읽고 저장한다.

## 현재 저장소 상태
- 초기화 시 원격 저장소에 브랜치나 커밋이 없었다.
- 블록 연결과 배치 로직은 Python 표준 라이브러리로 구현한다. 블록 조립 화면은 Pygame으로 실행한다. 의존성 설치와 데모 실행 명령은 아래 Pygame 데모 항목을 참고한다. 도구나 명령을 추측해서 기록하지 않는다.
- 기술 스택을 도입하면 실제 디렉터리 구조와 설치·실행·검증 명령을 이 파일에 갱신한다.
- 코드 변경 후에는 해당 변경에 적합한 검증을 수행하고, 실행하지 못한 검증은 명시한다.
- 폴더명과 파일명은 모두 영어로 작성한다. 한국어는 문서 내용과 게임 화면 문구에만 쓴다.
- 디렉터리 구조: `code/blocks_<이름>/`(학생별 블록 조립 코드), `images/backgrounds`, `images/equipment`, `images/characters`, `images/code_blocks`(이미지), `project_description.md`(기획 원문과 진행 기록), `todo.md`(할 일 목록), `story.md`(스토리 초안), `characters.md`(캐릭터 정의).

## Coding Style & Naming Conventions

Follow the conventions of the chosen language and framework, and use the project's formatter or linter once configured. Prefer descriptive names and small modules that make game behavior and block actions easy for student contributors to understand. Use consistent English identifiers in code; write player-facing Korean text in the project's chosen localization/content files rather than scattering it through logic.

## Testing Guidelines

블록 조립 테스트는 Python 표준 라이브러리의 unittest로 실행한다. 실행 명령은 아래 블록 조립 항목을 참고한다. 테스트 이름에는 검증할 동작을 명시한다. Verify gameplay changes in the relevant local run workflow once one exists.

## Commit & Pull Request Guidelines

Write detailed commit messages in Korean, as requested in `project_description.md`. State the change and its purpose; for example: `마을 주민의 농사 블록 동작 추가 — 지정된 구역에서 작물을 재배하도록 구현`. Pull requests should summarize the gameplay or tooling change, include test or manual verification results, link related issues when available, and attach screenshots or a short recording for visible UI/gameplay changes.

## Git 작업 명령

- `git remote -v`로 원격 저장소 주소를 확인한다.
- `git status --short --branch`로 현재 브랜치와 변경 파일을 확인한다.
- `git diff`로 작업 중인 변경을 보고, `git diff --cached`로 커밋할 변경을 검토한다.
- `git diff --check`와 `git diff --cached --check`로 공백 오류를 확인한다.
- `git commit -m "<한국어 제목>" -m "<변경 내용과 이유>"`로 커밋한다.
- `git push`로 현재 브랜치의 커밋을 원격 저장소에 올린다.

## PowerShell에서 문서 읽기

- `Get-Content -LiteralPath 'project_description.md' -Raw -Encoding UTF8`로 한국어 기획 문서를 읽는다.

## 블록 조립

- 블록 조립 규칙은 `code/blocks_alex/block_rules.md`에 기록한다.

- `python -B -m unittest discover -s "code/blocks_alex" -v`로 블록 연결과 배치 규칙을 검증한다.

### Pygame 데모

- 저장소 루트에서 `python -m pip install -r requirements.txt`로 Pygame을 설치한다.
- `python -B "code/blocks_alex/block_demo.py"`로 블록 조립 데모를 실행한다.
- 마우스 왼쪽 버튼으로 블록을 끈다. 빈 곳에 놓으면 따로 배치되고, 색으로 표시된 연결점 가까이에 놓으면 연결된다. R은 예제 초기화, Esc는 이동 취소다.

### 구재린 Pygame 데모

- Python 3.14에서는 `python -m pip install pygame-ce`로 의존성을 설치한다.
- `python -B 'code/blocks_jaerin/block_demo.py'`로 데모를 실행하고, `python -B -m unittest discover -s 'code/blocks_jaerin' -v`로 검증한다.
- 빈 조립판에 블록을 끌어 놓는다. 블록 위에 놓으면 바로 아래에 끼워 넣으며, ㄷ자 조건문과 반복문 안에 블록을 넣으면 높이가 늘어난다. 초기화도 실행 취소와 다시 실행이 가능하다.

### 배경 셀 격자 데모

- 배경은 100x100 셀, 한 셀은 50x50px이며 창(1520x720)은 왼쪽 게임 화면 약 58%(가운데 셀이 있도록 홀수인 11x9셀을 1.6배 확대, 셀 80px, 880x720px)와 오른쪽 블록 조립 화면 약 42%(640px)로 나눈다. 시작할 때 화면 가운데 셀(노란 테두리)이 맵 가운데 셀 (50, 50)에 온다. 바닥과 나무, 바위, 길, 강은 `code/game/stage1_map.py`의 `build_stage1_map()`이 만든 스테이지 1 맵(같은 seed면 같은 맵)을 `images/backgrounds/` 타일로 그린다. 가운데 (50, 50) 둘레는 나무와 길이 없는 빈 광장이고, 길은 구불구불한 짧은 가닥이 끊겼다 이어지며 하나만 다리로 강을 건넌다. G로 격자선을 켜고 끈다. 블록 조립 화면은 `code/blocks_alex`의 1024px 폭 화면을 축소해서 붙인다. 값은 `code/game/world_grid.py`와 `village_demo.py` 상단 상수에서 바꾼다.
- `python -B "code/game/village_demo.py"`로 실행한다(저장소 루트 기준이 아니라 `code/game`에서 `python -B village_demo.py`). W/A/S/D(상/좌/하/우)로 1x1 셀 영역의 주인공을 움직이면 화면이 따라간다(그림은 `images/characters/hero/`의 정면·후면·측면 걷기 시트, 왼쪽은 측면을 뒤집어 사용). 마우스로 블록을 끌어 조립한다. G는 격자선을 켜고 끈다. 주인공은 바위·산·강(다리 제외)과 나무 줄기에만 막히고 나뭇가지 부분은 지나간다(`Stage1Map.blocked_cells()`, `trunk_rects()`). 주인공은 마우스 커서 쪽(상하좌우)을 바라보고, 게임 화면에서 마우스 왼쪽을 클릭하면 허리의 칼을 휘둘러 바로 앞 3칸의 슬라임을 해치운다(칼은 도형으로 그린 임시 그림). 슬라임 규칙은 `code/game/slime.py`에 있다. R은 블록 예제 초기화, Esc는 이동 취소다.
- `python -B -m unittest discover -s "code/game" -v`로 검증한다(맵 생성 규칙 포함).

### 배경 타일 (여러 스테이지 공용)

- 타일 그림은 스테이지에 묶지 않고 `images/backgrounds/` 아래 종류별 폴더에 둔다(`ground`, `grass`, `rocks`, `water`, `roads`, `trees`, 전체 모습은 `tile_preview.png`). 스테이지마다 다른 것은 맵 데이터(`code/game/stage1_map.py` 같은 `stageN_map.py`)뿐이고, 맵은 이 타일을 경로 문자열로 가리킨다. 한 셀은 100x100px이고 도트(25x25칸을 4배)로 그렸다.
- 나무 파일 이름의 `1x1`, `1x2`, `2x2`, `2x3`은 가로 x 세로 셀 수(1, 2, 4, 6셀)이고 배경이 투명하다. 바닥 위에 겹쳐 그린다.
- 길(`roads/road_NN.png`)과 강(`water/river_NN.png`)은 이웃 연결 번호 NN(0~15)마다 한 장씩 있다. 위=1, 오른쪽=2, 아래=4, 왼쪽=8을 더한 값이며 `code/game/autotile.py`의 `neighbor_mask`가 계산한다. 길이 강을 건너는 셀은 `bridge_vertical.png`, `bridge_horizontal.png`를 쓴다.
- 그림을 다시 만들 때는 `python -m pip install pillow` 후 `python -B code/tile_art/generate_background_tiles.py`를 실행한다(저장소 루트 기준). 색과 모양은 이 스크립트에서 바꾼다.
- 연결 번호 규칙은 `code/game`에서 `python -B -m unittest discover -s . -v`로 검증한다.

### 재연 블록 조립 데모

- Windows에서는 `py -3.12 -m pip install -r requirements.txt`로 Pygame을 설치한다.
- `py -3.12 -B "code/blocks_jaeyeon/block_demo.py"`로 데모를 실행한다. 블록 종류와 부모를 선택한 뒤 아래, 오른쪽, 들여쓰기 버튼을 눌러 연결한다.
