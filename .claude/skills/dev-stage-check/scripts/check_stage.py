"""커밋을 새 작업 폴더에서 실행하고 기준 커밋과 비교한다."""

import argparse
import os
import re
import subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir

PC_PATH = re.compile(r"(?i:[a-z]:[\\/]+users[\\/])|[/]Users/|(?<![\w./~-])/home/[\w-][\w.-]*/")
TEST_COUNTS = re.compile(rb"\b(\d+) (passed|failed|skipped|xfailed|xpassed|errors?|deselected)\b")
UV_PYTHON = ("uv", "run", "--no-sync", "python")


class Results:
    def __init__(self):
        self.counts = Counter()

    def record(self, name, passed, detail=""):
        state = "건너뜀" if passed is None else "통과" if passed else "실패"
        self.counts[state] += 1
        print(f"[{state}] {name}" + (f" | {detail}" if detail else ""), flush=True)

    def finish(self):
        print(
            f"요약 통과 {self.counts['통과']}건, 실패 {self.counts['실패']}건, "
            f"건너뜀 {self.counts['건너뜀']}건"
        )
        return int(self.counts["실패"] > 0)


def run(folder, *args):
    # 호출한 셸의 모델 인증 정보, 활성 가상환경, Git 작업 경로를 물려주지 않는다.
    keys = (
        "PATH",
        "PATHEXT",
        "SYSTEMROOT",
        "COMSPEC",
        "HOME",
        "USERPROFILE",
        "APPDATA",
        "LOCALAPPDATA",
        "TMPDIR",
        "TMP",
        "TEMP",
        "LANG",
        "LC_ALL",
        "XDG_CACHE_HOME",
        "XDG_DATA_HOME",
        "UV_CACHE_DIR",
        "UV_PYTHON_INSTALL_DIR",
        "UV_OFFLINE",
        "HTTPS_PROXY",
        "HTTP_PROXY",
        "NO_PROXY",
        "SSL_CERT_FILE",
    )
    env = {key: os.environ[key] for key in keys if key in os.environ}
    env.update(
        PYTHONUTF8="1", PYTHONIOENCODING="utf-8", UV_PROJECT_ENVIRONMENT=str(folder / ".venv")
    )
    return subprocess.run(args, cwd=folder, env=env, stdin=subprocess.DEVNULL, capture_output=True)


def git(folder, *args):
    result = run(folder, "git", *args)
    if result.returncode:
        raise ValueError(f"git {args[0]} 실패 (종료 코드 {result.returncode})")
    return result.stdout


def commit(repo, revision):
    return (
        git(repo, "rev-parse", "--verify", "--end-of-options", revision + "^{commit}")
        .decode()
        .strip()
    )


def forbidden_words(repo, path):
    if path is None:
        return []
    path = path.resolve()
    for field in git(repo, "worktree", "list", "--porcelain", "-z").split(b"\0"):
        if field.startswith(b"worktree "):
            worktree = Path(os.fsdecode(field.removeprefix(b"worktree "))).resolve()
            if path.is_relative_to(worktree):
                raise ValueError("금지 낱말 파일은 저장소 밖에 두어야 합니다")
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError) as exc:
        raise ValueError("외부 금지 낱말 파일을 UTF-8로 읽을 수 없습니다") from exc
    return [word for line in lines if (word := line.strip())]


def pytest_counts(output):
    for line in reversed(output.splitlines()):
        matches = TEST_COUNTS.findall(line)
        if matches:
            return ", ".join(f"{count.decode()} {kind.decode()}" for count, kind in matches)
        if b"no tests ran" in line:
            return "실행한 시험 0개"
    return "시험 수 집계 없음"


def check_project(tree, results):
    sync = run(tree, "uv", "sync", "--frozen")
    synced = sync.returncode == 0
    results.record("uv sync --frozen", synced, "" if synced else f"종료 코드 {sync.returncode}")
    for args in (("ruff", "format", "--check", "."), ("ruff", "check", "."), ("pytest", "-q")):
        label = " ".join(args)
        if not synced:
            results.record(label, None, "의존성 동기화 실패")
            continue
        command = run(tree, *UV_PYTHON, "-m", *args)
        details = []
        if args[0] == "pytest":
            details.append(pytest_counts(command.stdout))
        if command.returncode:
            details.append(f"종료 코드 {command.returncode}")
        results.record(label, command.returncode == 0, ", ".join(details))
    lock = run(tree, "uv", "lock", "--check")
    results.record(
        "uv lock --check",
        lock.returncode == 0,
        "" if lock.returncode == 0 else f"종료 코드 {lock.returncode}",
    )
    return synced


def replay_demo(tree, scratch, name, *, synced=True):
    dialogue = Path("examples/demo") / f"{name}.json"
    responses = Path("src/dialogue/fixtures") / f"{name}_reads_v1.json"
    for path in (dialogue, responses):
        if not (tree / path).is_file():
            return False, f"{path.as_posix()} 없음"
    if not synced:
        return None, "의존성 동기화 실패"
    cli = (*UV_PYTHON, "-m", "src.dialogue", str(dialogue))
    records = scratch / f"{name}-fake.db"
    fake = run(tree, *cli, "--db", records, "--model", "fake", "--responses", responses)
    if fake.returncode:
        return False, f"fake 종료 코드 {fake.returncode}"
    if not records.is_file():
        return False, "fake 기록 DB 없음"
    replay = run(
        tree, *cli, "--db", scratch / f"{name}-replay.db", "--model", "replay", "--records", records
    )
    if replay.returncode:
        return False, f"replay 종료 코드 {replay.returncode}"
    if fake.stdout != replay.stdout:
        return (
            False,
            f"출력 불일치 (fake {len(fake.stdout)}바이트, replay {len(replay.stdout)}바이트)",
        )
    return True, f"{len(fake.stdout)}바이트 일치"


def check_demos(tree, scratch, synced, results):
    dialogues = sorted(
        path
        for path in (tree / "examples/demo").glob("*.json")
        if path.is_file() and not path.name.endswith("_expected.json")
    )
    if not dialogues:
        results.record("데모 재생", None, "데모 자료 없음")
        return
    for dialogue in dialogues:
        results.record(
            f"데모 {dialogue.stem}", *replay_demo(tree, scratch, dialogue.stem, synced=synced)
        )


def added_lines(patch):
    in_hunk = False
    for line in patch.split(b"\n"):
        if line.startswith(b"diff --git "):
            in_hunk = False
        elif line.startswith(b"@@ "):
            in_hunk = True
        elif in_hunk and line.startswith(b"+"):
            yield line[1:].decode("utf-8", errors="replace")


def check_changes(tree, base, target, words, results, *, allowed_paths=()):
    diff = ("diff", "--no-ext-diff", "--no-textconv", "--no-color")
    revisions = f"{base}...{target}"
    paths = git(
        tree,
        *diff,
        "--no-renames",
        "--name-only",
        "-z",
        revisions,
        "--",
        "docs/",
        ":(glob)examples/demo/*.json",
    )
    unexpected = []
    allowed = []
    for raw_name in filter(None, paths.split(b"\0")):
        name = os.fsdecode(raw_name)
        group = allowed if name in allowed_paths else unexpected
        group.append(name if name.isprintable() else repr(name))
    details = [", ".join(unexpected)] if unexpected else []
    if allowed:
        details.append("허용 " + ", ".join(allowed))
    results.record("손정답·데모 대화·문서 변경", not unexpected, " | ".join(details) or "0개")
    patch = git(tree, *diff, "--find-renames", "--unified=0", revisions, "--")
    count = sum(
        1
        for line in added_lines(patch)
        if "\u2014" in line or PC_PATH.search(line) or any(word in line for word in words)
    )
    results.record("추가된 줄의 금지 낱말", count == 0, f"{count}줄")


def check_stage(args, results):
    root = git(args.repo.resolve(), "rev-parse", "--show-toplevel").rstrip(b"\r\n")
    repo = Path(os.fsdecode(root)).resolve()
    target = commit(repo, args.target)
    base = commit(repo, args.base)
    words = forbidden_words(repo, args.forbidden)
    temp_root = Path(gettempdir()).resolve()
    if temp_root.is_relative_to(repo):
        temp_root = repo.parent
        if temp_root == repo:
            raise ValueError("저장소 밖에 임시 작업 폴더를 만들 수 없습니다")
    with TemporaryDirectory(prefix="stage-check-", dir=temp_root) as tmp:
        scratch = Path(tmp)
        tree = scratch / "checkout"
        git(repo, "worktree", "add", "--detach", str(tree), target)
        try:
            results.record("임시 작업 폴더", True, f"확인 {target[:7]}, 기준 {base[:7]}")
            synced = check_project(tree, results)
            check_demos(tree, scratch, synced, results)
            check_changes(tree, base, target, words, results, allowed_paths=set(args.allow))
        finally:
            if tree.resolve().parent != scratch.resolve():
                raise ValueError("임시 작업 폴더 경로가 달라 정리할 수 없습니다")
            git(repo, "worktree", "remove", "--force", str(tree))
    results.record("임시 작업 폴더 정리", True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="점검할 Git 저장소 경로")
    parser.add_argument("target", help="확인할 커밋")
    parser.add_argument("base", help="비교 기준 커밋")
    parser.add_argument("--forbidden", type=Path, help="저장소 밖 UTF-8 낱말 파일")
    parser.add_argument(
        "--allow",
        action="append",
        default=[],
        metavar="경로",
        help="변경을 허용할 보호 파일의 저장소 기준 상대 경로 (여러 번 지정 가능)",
    )
    args = parser.parse_args()
    results = Results()
    try:
        check_stage(args, results)
    except ValueError as exc:
        results.record("점검 실행", False, str(exc))
    except OSError as exc:
        results.record("점검 실행", False, f"{exc.strerror} (오류 {exc.errno})")
    return results.finish()


if __name__ == "__main__":
    raise SystemExit(main())
