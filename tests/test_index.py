"""문서 지도(docs/INDEX.md)와 문서 배치 계약을 검사한다.

틀린 인덱스는 없는 것보다 나쁘다. 문서를 추가·삭제·이동했는데 INDEX를 고치지 않으면
AI 모델이 없는 파일을 찾거나 있는 파일을 놓친다. 이 프로젝트는 검증마다 문서가 계속
늘어나므로 부패가 반드시 발생한다.

검사하는 것:

- INDEX에 적힌 경로가 실재하는가 (죽은 링크 차단)
- 실재하는 문서가 INDEX에 등록됐는가 (누락 차단 — 작업 문서 `docs/plan/` 은 빼고) · 진입에 필요한 핵심 문서가 링크됐는가
- 세션 시작 규칙이 조건 없이 로드되는가 (진입 경로 보장)
- 걷어낸 문서가 되살아나지 않았는가 (저장소 전체의 「앞으로의 계획」·개인 운용 상태 재유입 차단)
- 조사 등급 아래에 폴더가 없는가 (조사 문서는 한 장)
- 규칙 문서(`.claude/rules/` 와 모든 `CLAUDE.md`)가 INDEX 에 등록됐는가
- 경로 규칙의 `paths` 를 빠짐없이 읽을 수 있고, 글롭마다 저장소 파일을 무는가
- 필요할 때 실리는 규칙 문서가 글자 한도 아래인가
"""

import os
import re
from pathlib import Path

import pytest

from verify_lab.tracks import GRADE_STUDY, GRADE_SURVEY, GRADE_TRADING

PROJECT_ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = PROJECT_ROOT / "docs" / "INDEX.md"

# 마크다운 링크에서 경로를 뽑는다: [텍스트](경로)
MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

# INDEX 등록 의무에서 제외하는 경로.
# `.gitkeep` 은 git 구조 유지용 빈 파일이다.
REGISTRATION_EXEMPT = (
    "docs/INDEX.md",  # 자기 자신
    ".gitkeep",
)
WORK_DOCS_DIR = PROJECT_ROOT / "docs" / "plan"

# INDEX 등록 대상 폴더
REGISTERED_DIRS = ("docs", "reference")

# 세션 시작마다 조건 없이 로드되는 규칙. 여기에 진입 순서가 있다.
BOOTSTRAP_RULE_PATH = PROJECT_ROOT / ".claude" / "rules" / "session-bootstrap.md"

# 조사 등급 문서 폴더. **조사는 언제나 한 장이라 이 아래에 폴더를 두지 않는다** — 끝난 조사라
# 설계와 결과를 나눠 둘 이유가 없다(`.claude/rules/docs.md` 「배치는 «등급» 축이다」)
SURVEY_DIR = PROJECT_ROOT / "docs" / "조사"

# 저장소에서 걷어낸 문서.
# 되살아나면 저장소 전체의 「앞으로의 계획」과 작업 일지가 다시 쌓이고, 근거가 두 벌이 된다.
# 줄 끝 주석이 없는 항목은 이 두 줄이 사유다.
REMOVED_DOCUMENTS = (
    "docs/ROADMAP.md",
    "docs/HANDS_ON.md",
    "다음세션_프롬프트.md",
    "docs/research/CLAUDE.md",  # 옛 자리. 되살아나면 규칙이 두 벌이 된다
    "docs/context",  # 개인 운용 상태. 되살아나면 세션이 포트폴리오를 전제로 판단한다
)

RULES_DIR = PROJECT_ROOT / ".claude" / "rules"
WORKTREES_DIR = PROJECT_ROOT / ".claude" / "worktrees"
NON_PROJECT_DIRS = frozenset(
    {".git", ".venv", "venv", "storage", "node_modules", "__pycache__", ".pytest_cache", ".ruff_cache"}
)
RULE_TABLE_HEADING = "## 1. 규칙 문서"
ON_DEMAND_CHAR_LIMIT = 40_000
EMPTY_ALLOWED_GRADE_GLOBS = frozenset(f"docs/{grade}/**" for grade in (GRADE_STUDY, GRADE_TRADING, GRADE_SURVEY))
PATHS_KEY = re.compile(r"^paths\s*:(.*)$")
PATHS_ITEM = re.compile(r"""^\s*-\s+(?:"([^"]+)"|'([^']+)'|([^\s"'#*&!|>%@`\[\]{},?:][^#]*?))\s*(?:#.*)?$""")


def _index_text() -> str:
    """INDEX 본문을 읽는다."""
    return INDEX_PATH.read_text(encoding="utf-8")


def _linked_paths() -> list[Path]:
    """INDEX의 마크다운 링크 중 저장소 내부 경로만 해석해 반환한다."""
    resolved: list[Path] = []
    for raw in MARKDOWN_LINK.findall(_index_text()):
        if raw.startswith(("http://", "https://", "#", "mailto:")):
            continue
        # 앵커(#절)는 떼고 파일 경로만 본다
        target = (INDEX_PATH.parent / raw.split("#")[0]).resolve()
        resolved.append(target)
    return resolved


def _registration_exempt(path: Path) -> bool:
    relative = path.relative_to(PROJECT_ROOT).as_posix()
    return path.is_relative_to(WORK_DOCS_DIR) or any(part in relative for part in REGISTRATION_EXEMPT)


def _tracked_files() -> list[Path]:
    """INDEX에 등록돼야 하는 실제 파일 목록을 만든다."""
    tracked: list[Path] = []
    for dir_name in REGISTERED_DIRS:
        for path in (PROJECT_ROOT / dir_name).rglob("*"):
            if not path.is_file():
                continue
            if _registration_exempt(path):
                continue
            tracked.append(path)
    return tracked


def _front_matter(text: str) -> str:
    """규칙 문서 앞머리의 YAML frontmatter 를 반환한다.

    Args:
        text: 규칙 문서 본문

    Returns:
        구분자(`---`) 사이의 내용. frontmatter 가 없으면 빈 문자열
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ""

    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return "\n".join(lines[1:index])
    return ""


def _rule_table_links() -> set[Path]:
    text = _index_text()
    start = text.find(RULE_TABLE_HEADING)
    if start < 0:
        return set()
    end = text.find("\n## ", start + len(RULE_TABLE_HEADING))
    section = text[start : end if end >= 0 else len(text)]
    return {
        (INDEX_PATH.parent / raw.split("#")[0]).resolve()
        for raw in MARKDOWN_LINK.findall(section)
        if not raw.startswith(("http://", "https://", "#", "mailto:"))
    }


def _claude_md_files() -> list[Path]:
    found: list[Path] = []
    for directory, subdirs, files in os.walk(PROJECT_ROOT):
        subdirs[:] = [
            name for name in subdirs if name not in NON_PROJECT_DIRS and Path(directory, name) != WORKTREES_DIR
        ]
        if "CLAUDE.md" in files:
            found.append(Path(directory) / "CLAUDE.md")
    return sorted(found)


def _rule_documents() -> list[Path]:
    return sorted([*RULES_DIR.rglob("*.md"), *_claude_md_files()])


def _paths_entries(front_matter: str) -> tuple[list[str], list[str]] | None:
    lines = front_matter.splitlines()
    starts = [index for index, line in enumerate(lines) if PATHS_KEY.match(line)]
    if not starts:
        return None

    start = starts[0]
    inline = lines[start].split(":", 1)[1].strip()
    globs: list[str] = []
    unreadable: list[str] = [lines[start]] if inline and not inline.startswith("#") else []
    for line in lines[start + 1 :]:
        if not line.strip() or line.strip().startswith("#"):
            continue
        if not (line[0].isspace() or line.startswith("-")):
            break
        matched = PATHS_ITEM.match(line)
        if matched is None:
            unreadable.append(line)
        else:
            globs.append(next(group for group in matched.groups() if group))
    return globs, unreadable


def _path_scoped_rules() -> list[tuple[Path, tuple[list[str], list[str]]]]:
    scoped: list[tuple[Path, tuple[list[str], list[str]]]] = []
    for rule in sorted(RULES_DIR.rglob("*.md")):
        entries = _paths_entries(_front_matter(rule.read_text(encoding="utf-8")))
        if entries is not None:
            scoped.append((rule, entries))
    return scoped


def _project_files(pattern: str) -> list[Path]:
    search = f"{pattern}/*" if pattern.endswith("**") else pattern
    return [path for path in PROJECT_ROOT.glob(search) if path.is_file() and "__pycache__" not in path.parts]


def _glob_problem(pattern: str) -> str | None:
    if pattern in EMPTY_ALLOWED_GRADE_GLOBS:
        return None
    try:
        matched = _project_files(pattern)
    except Exception as error:
        return f"는 글롭으로 읽을 수 없습니다({error}) — 저장소 루트 기준 상대 경로로 쓰고, `**` 은 경로 한 칸 전체로만 씁니다"
    if matched:
        return None
    return "가 저장소 파일을 하나도 물지 않아 이 규칙이 거기서 실리지 않습니다 — 경로 오타를 고치고, 중괄호 글롭은 항목을 나눠 씁니다"


def test_index_exists() -> None:
    """
    목적: 문서 지도가 존재한다는 계약을 고정한다.

    Given: 저장소 루트
    When: docs/INDEX.md 를 찾는다
    Then: 파일이 존재하고 비어 있지 않다
    """
    assert INDEX_PATH.is_file(), f"문서 지도가 없습니다: {INDEX_PATH}"
    assert _index_text().strip(), "문서 지도가 비어 있습니다"


def test_index_links_resolve() -> None:
    """
    목적: INDEX에 적힌 경로가 전부 실재함을 고정한다 (죽은 링크 차단).

    Given: INDEX의 모든 내부 마크다운 링크
    When: 각 경로를 파일 시스템에서 확인한다
    Then: 존재하지 않는 경로가 하나도 없다
    """
    missing = [p for p in _linked_paths() if not p.exists()]
    assert not missing, "INDEX가 존재하지 않는 경로를 가리킵니다:\n" + "\n".join(
        f"  - {p.relative_to(PROJECT_ROOT) if PROJECT_ROOT in p.parents else p}" for p in missing
    )


def test_all_documents_registered() -> None:
    """
    목적: docs/ 와 reference/ 의 모든 파일이 INDEX에 등록됨을 고정한다 (누락 차단 — 작업 문서 `docs/plan/` 은 빼고).

    Given: 등록 의무 대상 폴더의 실제 파일 목록
    When: INDEX가 링크한 경로 집합과 대조한다
    Then: 등록되지 않은 파일이 하나도 없다
    """
    linked = set(_linked_paths())
    unregistered = [p for p in _tracked_files() if p.resolve() not in linked]
    assert not unregistered, "INDEX에 등록되지 않은 문서가 있습니다. docs/INDEX.md 에 추가하세요:\n" + "\n".join(
        f"  - {p.relative_to(PROJECT_ROOT)}" for p in sorted(unregistered)
    )


@pytest.mark.parametrize(
    ("relative", "exempt"),
    [
        ("docs/plan/20261219_작업/계획서.md", True),
        ("docs/plan/20261219_작업/인계서.md", True),
        ("docs/plan.md", False),
        ("docs/planning.md", False),
        ("docs/조사/plan/계획서.md", False),
        ("reference/plan/계획서.md", False),
    ],
)
def test_INDEX_등록_의무는_작업_문서_폴더_docs_plan_아래만_뺀다(relative: str, exempt: bool) -> None:
    assert _registration_exempt(PROJECT_ROOT / relative) == exempt


@pytest.mark.parametrize(
    "required",
    [
        "CLAUDE.md",
    ],
)
def test_core_documents_linked(required: str) -> None:
    """
    목적: 진입에 반드시 필요한 문서가 INDEX에서 빠지지 않음을 고정한다.

    Given: 핵심 문서 경로
    When: INDEX가 링크한 경로 집합을 확인한다
    Then: 해당 문서가 링크돼 있다
    """
    target = (PROJECT_ROOT / required).resolve()
    assert target in set(_linked_paths()), f"INDEX에 핵심 문서 링크가 없습니다: {required}"


def test_bootstrap_rule_exists() -> None:
    """
    목적: 세션 시작 규칙이 존재한다는 계약을 고정한다.

    Given: 저장소의 .claude/rules/
    When: session-bootstrap.md 를 찾는다
    Then: 파일이 존재하고 비어 있지 않다
    """
    assert BOOTSTRAP_RULE_PATH.is_file(), f"세션 시작 규칙이 없습니다: {BOOTSTRAP_RULE_PATH}"
    assert BOOTSTRAP_RULE_PATH.read_text(encoding="utf-8").strip(), "세션 시작 규칙이 비어 있습니다"


def test_bootstrap_rule_loads_unconditionally() -> None:
    """
    목적: 세션 시작 규칙이 조건 없이 로드됨을 고정한다.

    `paths` frontmatter 가 붙으면 그 경로의 파일을 열 때만 로드된다. 진입 순서를 정하는
    규칙이 그렇게 되면 첫 작업 전에는 보이지 않아 목적을 잃는다.

    Given: session-bootstrap.md 의 본문
    When: 앞머리의 frontmatter 를 확인한다
    Then: paths 필드가 없다
    """
    text = BOOTSTRAP_RULE_PATH.read_text(encoding="utf-8")
    front_matter = _front_matter(text)

    assert "paths:" not in front_matter, (
        "세션 시작 규칙에 paths frontmatter 가 있습니다. "
        "조건부로 바뀌어 첫 작업 전에 로드되지 않습니다:\n"
        f"  - {BOOTSTRAP_RULE_PATH.relative_to(PROJECT_ROOT)}"
    )


def test_survey_grade_has_no_folders() -> None:
    """
    목적: 조사 문서가 언제나 한 장(`docs/조사/<이름>.md`)이라는 배치 계약을 고정한다.

    폴더형이 다시 생겨도 다른 검사는 전부 통과한다 — INDEX 등록과 결과 문서 계약은 두 모양을 다 받는다.

    Given: docs/조사/
    When: 그 안의 폴더를 모은다 (이름만 본다)
    Then: 하나도 없다
    """
    # Given — 경로가 틀려 빈 목록으로 통과하는 것을 막는다
    assert SURVEY_DIR.is_dir(), f"조사 문서 폴더가 없습니다: {SURVEY_DIR.relative_to(PROJECT_ROOT)}"

    # When
    folders = sorted(path.name for path in SURVEY_DIR.iterdir() if path.is_dir())

    # Then
    assert not folders, (
        "조사 등급 아래에 폴더가 있습니다:\n"
        + "\n".join(f"  - docs/조사/{name}/" for name in folders)
        + "\n  조사 문서는 `docs/조사/<이름>.md` 한 장으로 합칩니다 (.claude/rules/docs.md 「배치는 «등급» 축이다」)"
    )


@pytest.mark.parametrize("removed", REMOVED_DOCUMENTS)
def test_removed_documents_stay_removed(removed: str) -> None:
    """
    목적: 걷어낸 문서가 되살아나지 않음을 고정한다.

    이 저장소의 docs 는 「현재 상태와 분석 결과」를 담고, 작업마다의 작업 문서는 `docs/plan/` 에만 둔다.
    저장소 전체를 두고 쓰던 진행 일지와 앞으로의 계획, 개인 운용 상태는 다시 쌓이기 쉬우므로
    경로 단위로 막는다.

    Given: 재편에서 삭제한 문서 경로
    When: 파일 시스템에서 확인한다
    Then: 존재하지 않는다
    """
    target = PROJECT_ROOT / removed
    assert not target.exists(), (
        f"걷어낸 문서가 되살아났습니다: {removed}\n"
        "  그 경로를 지우세요. 되살려야 한다면 tests/test_index.py 의 REMOVED_DOCUMENTS 에서\n"
        "  그 줄과 사유를 먼저 고치세요 (사유는 그 줄 끝 주석, 없으면 목록 위 주석에 있습니다)"
    )


def test_규칙_문서는_모두_INDEX_규칙_문서_절에_등록돼_있다() -> None:
    linked = _rule_table_links()

    unregistered = [path for path in _rule_documents() if path.resolve() not in linked]

    assert linked, (
        f"docs/INDEX.md 에서 「{RULE_TABLE_HEADING}」 절을 찾지 못했습니다 — 절 제목을 바꿨으면 이 테스트의 RULE_TABLE_HEADING 도 고칩니다"
    )
    assert not unregistered, (
        "INDEX 「규칙 문서」 표에 없는 규칙 문서가 있습니다 — docs/INDEX.md 에 행을 더하고 로드 칸에 실리는 때를 적습니다:\n"
        + "\n".join(f"  - {path.relative_to(PROJECT_ROOT)}" for path in unregistered)
    )


@pytest.mark.parametrize(
    ("front_matter", "expected"),
    [
        ("paths:\n  - \"docs/**\"\n  - 'src/a.py'\n  - scripts/*.py", (["docs/**", "src/a.py", "scripts/*.py"], [])),
        ("paths:\n- docs/**", (["docs/**"], [])),
        ('paths: ["docs/**"]', ([], ['paths: ["docs/**"]'])),
        ('paths:\n  - "docs/**"\n  docs/x\nother: 1', (["docs/**"], ["  docs/x"])),
        ('paths: # 주석\n  - "a/**" # 끝 주석\n# 첫 칸 주석\n  # 들여쓴 주석\n  - b/**', (["a/**", "b/**"], [])),
        ("paths:\n  - **/*.py\n  - *.md", ([], ["  - **/*.py", "  - *.md"])),
        ("description: x", None),
    ],
)
def test_paths_항목을_YAML_꼴대로_읽고_못_읽은_줄을_남긴다(
    front_matter: str, expected: tuple[list[str], list[str]] | None
) -> None:
    assert _paths_entries(front_matter) == expected


@pytest.mark.parametrize(
    ("pattern", "passes"),
    [
        ("src/verify_lab/studies/**", True),
        ("docs/검증/**", True),
        ("docs/없는_등급/**", False),
        ("src/verify_lab/studys/**", False),
        ("src/verify_lab/studies/**/", False),
        ("/src/verify_lab/**", False),
        ("src/**.py", False),
        (".", False),
        ("./", False),
    ],
)
def test_글롭_판정은_파일을_무는_글롭과_빈_등급_폴더만_통과시키고_읽을_수_없는_글롭에서_멈추지_않는다(
    pattern: str, passes: bool
) -> None:
    assert (_glob_problem(pattern) is None) == passes


def test_경로_규칙의_paths_는_빠짐없이_읽히고_글롭마다_저장소_파일을_문다() -> None:
    rules = _path_scoped_rules()

    problems: list[str] = []
    for rule, (globs, unreadable) in rules:
        name = rule.relative_to(PROJECT_ROOT)
        problems += [
            f'  - {name}: paths 의 이 줄을 읽지 못했습니다 — 항목은 `- "글롭"` 꼴로 한 줄에 하나씩 씁니다: {line.strip()}'
            for line in unreadable
        ]
        if not globs:
            problems.append(f"  - {name}: paths 에 항목이 없습니다")
        problems += [f"  - {name}: 「{pattern}」 {problem}" for pattern in globs if (problem := _glob_problem(pattern))]

    assert rules, f"paths 가 있는 경로 규칙을 하나도 찾지 못했습니다: {RULES_DIR.relative_to(PROJECT_ROOT)}"
    assert not problems, "경로 규칙의 paths 가 어긋났습니다:\n" + "\n".join(problems)


def test_필요할_때_실리는_규칙_문서는_글자_한도_아래다() -> None:
    on_demand = [rule for rule, _ in _path_scoped_rules()] + [
        path for path in _claude_md_files() if path.parent != PROJECT_ROOT
    ]

    oversized = {
        path: size for path in on_demand if (size := len(path.read_text(encoding="utf-8"))) > ON_DEMAND_CHAR_LIMIT
    }

    assert not oversized, (
        f"필요할 때 실리는 규칙 문서가 {ON_DEMAND_CHAR_LIMIT:,}자를 넘습니다 — 200K 문맥에서는 앞부분만 실리고 나머지는 Read 로 열 때까지 빠집니다"
        "(Claude Code 공식 memory 문서 「Claude ignores the end of my subdirectory CLAUDE.md」 · 2026-12-13 확인)."
        " 절을 다른 규칙 파일로 나눕니다:\n"
        + "\n".join(f"  - {path.relative_to(PROJECT_ROOT)}: {size:,}자" for path, size in oversized.items())
    )
