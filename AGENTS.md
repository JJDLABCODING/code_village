# 저장소 작업 지침

## 프로젝트 개요
- 중학생 2명과 코딩 선생님이 함께 만드는 코딩 교육용 마을 성장 게임이다.
- 원격 저장소: https://github.com/JJDLABCODING/code_village.git
- 기획의 원문은 `프로젝트설명.md`, 정리된 스토리 초안은 `story.md`에서 관리한다.
- 게임은 탑다운 시점이며, 화면 왼쪽은 게임 화면, 오른쪽은 블록 조립 영역으로 구성한다.
- 플레이어는 방향키와 마우스로 주인공을 조작하고, 주민의 행동은 직업별 블록 코딩으로 지정한다.

## 협업 규칙
- 사용자에게 설명할 때는 한국어를 기본으로 사용한다.
- 푸시 전 커밋 제목과 본문을 한국어로 작성하고 변경 내용과 이유를 구체적으로 설명한다.
- 중요한 사용자 지시와 반복해서 쓸 작업 명령이 생기거나 바뀌면, 작업을 마치기 전에 별도 요청 없이 `AGENTS.md`에 추가하거나 갱신한다. 비밀 정보와 일회성 실행 로그는 기록하지 않는다.
- 게임 개발 단계나 구현 상태가 달라지면 `프로젝트설명.md`의 게임 개발 진행 상황에 날짜와 변경 내용을 기록한다.
- 할 일이 생기면 `해야할일목록.md`의 해야 할 일에 추가하고, 완료한 일은 한 일로 옮긴다.
- 스토리는 확정된 설정이 아닌 초안이다. 새로운 제안과 확정된 요구사항을 구별한다.
- 학생들이 이해하고 수정할 수 있도록 작고 명확한 단위로 구현하고 설명한다.
- 원본 기획 문서를 임의로 덮어쓰지 않는다. 한국어 문서는 UTF-8로 읽고 저장한다.

## 현재 저장소 상태
- 초기화 시 원격 저장소에 브랜치나 커밋이 없었다.
- 블록 조립 규칙과 Pygame 데모를 구현했다. 현재 설치·실행·검증 명령은 아래 블록 조립 절에 기록한다.
- 기술 스택을 도입하면 실제 디렉터리 구조와 설치·실행·검증 명령을 `AGENTS.md`에 갱신한다.
- 코드 변경 후에는 해당 변경에 적합한 검증을 수행하고, 실행하지 못한 검증은 명시한다.

## Coding Style & Naming Conventions

Follow the conventions of the chosen language and framework, and use the project's formatter or linter once configured. Prefer descriptive names and small modules that make game behavior and block actions easy for student contributors to understand. Use consistent English identifiers in code; write player-facing Korean text in the project's chosen localization/content files rather than scattering it through logic.

## Testing Guidelines

블록 조립 규칙은 Python 표준 라이브러리의 unittest로 검증한다. 테스트 이름에 확인하는 동작을 드러내고, 필요한 검증 명령은 이 파일에 기록한다. 게임 동작을 변경하면 관련 로컬 실행 절차로 확인한다.

## Commit & Pull Request Guidelines

Write detailed commit messages in Korean, as requested in `프로젝트설명.md`. State the change and its purpose; for example: `마을 주민의 농사 블록 동작 추가 — 지정된 구역에서 작물을 재배하도록 구현`. Pull requests should summarize the gameplay or tooling change, include test or manual verification results, link related issues when available, and attach screenshots or a short recording for visible UI/gameplay changes.

## Git 작업 명령

- `git remote -v`로 원격 저장소 주소를 확인한다.
- `git status --short --branch`로 현재 브랜치와 변경 파일을 확인한다.
- `git diff`로 작업 중인 변경을 보고, `git diff --cached`로 커밋할 변경을 검토한다.
- `git diff --check`와 `git diff --cached --check`로 공백 오류를 확인한다.
- `git commit -m "<한국어 제목>" -m "<변경 내용과 이유>"`로 커밋한다.
- `git push`로 현재 브랜치의 커밋을 원격 저장소에 올린다.

## PowerShell에서 문서 읽기

- `Get-Content -LiteralPath '프로젝트설명.md' -Raw -Encoding UTF8`로 한국어 기획 문서를 읽는다.

## 블록 조립

- 블록 조립 규칙은 `코드/블럭/block_rules.md`에 기록한다.
- 조립 규칙은 `코드/블럭/block_rules.py`에 있으며, Python 표준 라이브러리만 사용한다.
- 저장소 루트에서 `python -B -m unittest discover -s '코드/블럭' -v`로 조립 규칙을 검증한다.
- Pygame 조립 데모는 `코드/블럭/block_demo.py`에 있다. 저장소 루트에서 `python -m pip install pygame-ce`로 의존성을 설치하고 `python -B '코드/블럭/block_demo.py'`로 실행한다.
- 데모는 빈 조립판에서 시작한다. 드래그 중인 블록의 가운데는 마우스 커서와 일치한다.
- 연결할 블록을 대상의 아래쪽이나 오른쪽에 놓는다. 아래쪽 연결은 대상의 왼쪽이나 오른쪽 가장자리에서 놓아도 같은 위치에 붙는다. 연결된 블록 사이에는 10픽셀 간격을 두고 아래쪽 블록은 위 블록과 가로 위치를 맞춘다. 조건문 오른쪽에는 행동, 비교문, 대입문만 연결할 수 있다. 붙인 블록을 왼쪽 목록에 놓아 떼고 실행 취소로 복원할 수 있다.
- 조립판의 빈 곳에 놓으면 커서 위치에 독립된 블록을 배치한다. 드래그 중 연결 가능한 위치에서는 대상 블록의 해당 모서리를 강조한다.
- 조건문과 반복문의 ㄷ자 안에 블록을 놓으면 내부에 연결된다. 조건문 안에도 다른 조건문을 넣을 수 있다. 안쪽 블록 아래에 이어 붙이거나 떼면 바깥 블록 높이가 바뀐다.
- 반복문 내부와 조건문 아래에는 넓은 연결 판정 범위를 쓰고, 노란 연결 표시에는 기존의 좁은 범위를 쓰며, 드래그 미리보기가 그 범위에 닿으면 표시한다.
- 기존 블록 위에 놓으면 그 블록 바로 아래에 끼워 넣는다. 실행 취소로 되돌린 조립은 다시 실행으로 복원할 수 있다.
- 초기화도 실행 취소로 되돌리고 다시 실행으로 적용할 수 있다.
