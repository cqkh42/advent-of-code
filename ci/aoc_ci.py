#!/usr/bin/env python3
"""CI helper: fetch puzzle data politely, benchmark solutions, update README.

Subcommands
-----------
sync    Fetch any *missing* inputs/answers for implemented puzzles, slowly,
        with a hard cap on requests per run. Never re-fetches cached data.
bench   Run every implemented puzzle offline (one subprocess per part, with a
        timeout), check the answers and write results JSON.
readme  Rewrite the badge and timing sections of README.md from the results.

The aocd cache lives in $AOCD_DIR (see ci/cache.sh, which keeps it encrypted
on the ``aoc-data`` branch). The user's aocd id is kept in
``$AOCD_DIR/user_id`` so the session token is only needed when there is
actually something new to download.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "aoc_cqkh42"
STATE_FILE = "ci_state.json"




def days_in(year: int) -> int:
    """From 2025 onwards Advent of Code has 12 days instead of 25."""
    return 25 if year < 2025 else 12


def max_stars(year: int) -> int:
    return days_in(year) * 2


# --------------------------------------------------------------------------
# Discovery
# --------------------------------------------------------------------------
def _is_stub(func: ast.FunctionDef) -> bool:
    """True if a function body is only docstrings / ``...`` / ``pass``."""
    for stmt in func.body:
        if isinstance(stmt, ast.Pass):
            continue
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        return False
    return True


def implemented_parts(path: Path) -> set[str]:
    """Which parts ('a', 'b') a solution module actually implements."""
    try:
        tree = ast.parse(path.read_text())
    except SyntaxError:
        return set()
    parts = set()
    # legacy layout (most of 2020): module-level part_a / part_b functions
    for item in tree.body:
        if isinstance(item, ast.FunctionDef) and item.name in ("part_a", "part_b"):
            if not _is_stub(item):
                parts.add(item.name[-1])
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "Solution":
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name in (
                    "part_a",
                    "part_b",
                ):
                    if not _is_stub(item):
                        parts.add(item.name[-1])
    return parts


def discover(years: list[int] | None = None) -> dict[tuple[int, int], set[str]]:
    found = {}
    for year_dir in sorted(PACKAGE.glob("year_*")):
        year = int(year_dir.name.split("_")[1])
        if years and year not in years:
            continue
        for day_file in sorted(year_dir.glob("day_*.py")):
            day = int(day_file.stem.split("_")[1])
            if day > days_in(year):
                continue
            parts = implemented_parts(day_file)
            if parts:
                found[(year, day)] = parts
    return found


def source_hash(year: int, day: int) -> str:
    path = PACKAGE / f"year_{year}" / f"day_{day:02}.py"
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


# --------------------------------------------------------------------------
# Cache layout helpers (mirrors aocd's own layout so local runs share it)
# --------------------------------------------------------------------------
def aocd_dir() -> Path:
    return Path(os.environ.get("AOCD_DIR", Path.home() / ".config" / "aocd")).expanduser()


def memo_dir() -> Path:
    user_id_file = aocd_dir() / "user_id"
    if not user_id_file.exists():
        sys.exit(
            f"{user_id_file} missing: seed the cache first (see ci/README.md)"
        )
    return aocd_dir() / user_id_file.read_text().strip()


def input_path(year: int, day: int) -> Path:
    return memo_dir() / f"{year}_{day:02d}_input.txt"


def answer_path(year: int, day: int, part: str) -> Path:
    return memo_dir() / f"{year}_{day:02d}{part}_answer.txt"


def is_final_day(year: int, day: int) -> bool:
    return day == days_in(year)


def known_answer(year: int, day: int, part: str) -> str | None:
    if is_final_day(year, day) and part == "b":
        return None  # there is no puzzle, just a free star
    path = answer_path(year, day, part)
    return path.read_text().strip() if path.exists() else None


def load_state() -> dict:
    path = memo_dir() / STATE_FILE
    return json.loads(path.read_text()) if path.exists() else {}


def save_state(state: dict) -> None:
    (memo_dir() / STATE_FILE).write_text(json.dumps(state, indent=1, sort_keys=True))


def gh_output(key: str, value: str) -> None:
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as fh:
            fh.write(f"{key}={value}\n")


def gh_annotate(level: str, msg: str) -> None:
    print(f"::{level}::{msg}" if os.environ.get("GITHUB_ACTIONS") else f"{level}: {msg}")


# --------------------------------------------------------------------------
# sync
# --------------------------------------------------------------------------
def plan_requests(puzzles, state) -> list[tuple[str, int, int]]:
    """Work out the minimum set of requests needed. Pure local checks."""
    todo = []
    for (year, day), parts in sorted(puzzles.items()):
        if not input_path(year, day).exists():
            todo.append(("input", year, day))
        missing = [
            p
            for p in sorted(parts)
            if not (is_final_day(year, day) and p == "b")
            and known_answer(year, day, p) is None
        ]
        if missing:
            # Only ask the puzzle page again if the solution code changed
            # since we last asked (i.e. you've probably just solved it).
            key = f"{year}/{day}"
            if state.get("page_checked", {}).get(key) != source_hash(year, day):
                todo.append(("page", year, day))
    return todo


def cmd_sync(args) -> int:
    puzzles = discover(args.years)
    state = load_state()
    todo = plan_requests(puzzles, state)
    print(f"{len(puzzles)} implemented puzzles, {len(todo)} request(s) needed")
    gh_output("token_dead", "false")
    if not todo:
        return 0

    token = os.environ.get("AOC_SESSION", "").strip()
    if not token:
        gh_annotate("warning", "AOC_SESSION not set; skipping download of new data")
        gh_output("token_dead", "true")
        return 0

    # Map the token to the cached user id ourselves, so aocd doesn't need to
    # hit /settings to discover it. We never persist the token to the cache.
    from aocd import models, utils  # noqa: PLC0415
    from aocd.exceptions import DeadTokenError  # noqa: PLC0415

    user_id = (aocd_dir() / "user_id").read_text().strip()
    models.User._token2id = {token: user_id}
    try:
        # one cheap request to validate the token before doing real work
        owner = utils.get_owner(token)
    except DeadTokenError:
        gh_annotate(
            "error",
            "AoC session token has expired. Update the AOC_SESSION secret; "
            "timings below use cached data only.",
        )
        gh_output("token_dead", "true")
        return 0
    if owner != user_id:
        gh_annotate("error", f"AOC_SESSION belongs to {owner}, cache is for {user_id}")
        gh_output("token_dead", "true")
        return 0

    user = models.User(token)
    todo = todo[: args.max_requests]
    page_checked = state.setdefault("page_checked", {})
    for i, (kind, year, day) in enumerate(todo):
        time.sleep(args.delay)  # be a good neighbour
        puzzle = models.Puzzle(year=year, day=day, user=user)
        try:
            if kind == "input":
                print(f"[{i + 1}/{len(todo)}] fetching input {year}/{day:02}")
                puzzle.input_data  # noqa: B018 - property fetches & caches
            else:
                print(f"[{i + 1}/{len(todo)}] checking answers {year}/{day:02}")
                puzzle._request_puzzle_page()  # caches any revealed answers
                page_checked[f"{year}/{day}"] = source_hash(year, day)
        except Exception as exc:  # noqa: BLE001
            gh_annotate("warning", f"{kind} {year}/{day}: {exc}")
    save_state(state)
    remaining = len(plan_requests(puzzles, state))
    if remaining:
        print(f"{remaining} request(s) deferred to the next run")
    return 0


# --------------------------------------------------------------------------
# bench
# --------------------------------------------------------------------------
WORKER = r"""
import importlib, json, sys, time
year, day, part, path, repeats = sys.argv[1:]
data = open(path, encoding="utf-8").read().rstrip("\r\n")
module = importlib.import_module(f"aoc_cqkh42.year_{year}.day_{int(day):02}")
if hasattr(module, "Solution"):
    run = lambda: getattr(module.Solution(data), f"part_{part}")()
elif part == "a":
    run = lambda: module.part_a(data)
else:  # legacy part_b may want part a's answer: compute it outside the timer
    answer_a = module.part_a(data)
    run = lambda: module.part_b(data, answer_a=answer_a)
times = []
for _ in range(int(repeats)):
    t0 = time.perf_counter()
    answer = run()
    times.append(time.perf_counter() - t0)
    if times[-1] > 1:  # slow puzzle: one run is plenty
        break
print(json.dumps({"answer": None if answer is None else str(answer), "times": times}))
"""


@dataclass
class PartResult:
    status: str  # pass | fail | unknown | timeout | error | no_input
    seconds: float | None = None
    detail: str | None = None


def run_part(year, day, part, timeout, repeats) -> PartResult:
    path = input_path(year, day)
    if not path.exists():
        return PartResult("no_input")
    try:
        proc = subprocess.run(
            [sys.executable, "-c", WORKER, str(year), str(day), part, str(path), str(repeats)],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=ROOT,
            # belt and braces: solutions must never touch the network here
            env={**os.environ, "AOC_SESSION": "", "https_proxy": "http://127.0.0.1:9"},
        )
    except subprocess.TimeoutExpired:
        return PartResult("timeout", float(timeout))
    if proc.returncode != 0:
        last = (proc.stderr.strip().splitlines() or ["?"])[-1]
        return PartResult("error", detail=last[:200])
    out = json.loads(proc.stdout.strip().splitlines()[-1])
    seconds = min(out["times"])
    expected = known_answer(year, day, part)
    if expected is None:
        status = "unknown"
    elif out["answer"] == expected:
        status = "pass"
    else:
        status = "fail"
    # never write the answer itself into the results (they get published)
    return PartResult(status, seconds)


def cmd_bench(args) -> int:
    puzzles = discover(args.years)
    results = {}
    for (year, day), parts in sorted(puzzles.items()):
        for part in sorted(parts):
            res = run_part(year, day, part, args.timeout, args.repeats)
            results[f"{year}/{day}/{part}"] = asdict(res)
            secs = f"{res.seconds:.4f}s" if res.seconds is not None else ""
            print(f"{year}/{day:02} {part}: {res.status:8} {secs} {res.detail or ''}")
    payload = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": sys.version.split()[0],
        "results": results,
    }
    Path(args.output).write_text(json.dumps(payload, indent=1))
    failures = [k for k, v in results.items() if v["status"] in ("fail", "error")]
    if failures:
        gh_annotate("warning", f"failing puzzles: {', '.join(failures)}")
    return 0


# --------------------------------------------------------------------------
# readme
# --------------------------------------------------------------------------
STATUS_ICON = {
    "pass": "✅",
    "fail": "❌",
    "unknown": "❔",
    "timeout": "⏱️",
    "error": "💥",
    "no_input": "📭",
}


def fmt_seconds(s: float) -> str:
    if s < 1e-3:
        return f"{s * 1e6:.0f} µs"
    if s < 1:
        return f"{s * 1e3:.0f} ms"
    return f"{s:.1f} s"


def badge(year: int, stars: int) -> str:
    total = max_stars(year)
    frac = stars / total
    colour = (
        "brightgreen" if frac == 1
        else "green" if frac >= 0.75
        else "yellowgreen" if frac >= 0.5
        else "yellow" if frac >= 0.25
        else "orange" if stars
        else "lightgrey"
    )
    label = quote(f"{stars:02}/{total} ⭐", safe="")
    return f"![{year}: {stars}/{total}](https://img.shields.io/badge/{year}-{label}-{colour})"


def year_stars(year: int, results: dict) -> int:
    stars = 0
    for day in range(1, days_in(year) + 1):
        for part in "ab":
            if is_final_day(year, day) and part == "b":
                continue
            if results.get(f"{year}/{day}/{part}", {}).get("status") == "pass":
                stars += 1
    if stars == max_stars(year) - 1:
        stars += 1  # the final free star, awarded once all others are earned
    return stars


def cell(entry: dict | None) -> str:
    if not entry:
        return ""
    icon = STATUS_ICON[entry["status"]]
    secs = entry.get("seconds")
    if entry["status"] == "timeout":
        return f"{icon} >{fmt_seconds(secs)}"
    return f"{icon} {fmt_seconds(secs)}" if secs is not None else icon


def render(payload: dict) -> tuple[str, str]:
    results = payload["results"]
    years = sorted(
        {int(y) for y in (p.name.split("_")[1] for p in PACKAGE.glob("year_*"))}
    )
    badges = "\n".join(badge(y, year_stars(y, results)) for y in years)

    sections = [
        f"_Last run {payload['generated']} on GitHub Actions (Python "
        f"{payload['python']}). Each part is timed from a fresh process "
        "including parsing; best of up to 3 runs. Shared CI runners are noisy, "
        "so treat these as ballpark figures._",
        "",
        " ".join(f"{icon} {name}" for name, icon in STATUS_ICON.items()),
        "",
    ]
    for year in reversed(years):
        rows = []
        total = 0.0
        for day in range(1, days_in(year) + 1):
            a = results.get(f"{year}/{day}/a")
            b = results.get(f"{year}/{day}/b")
            if not (a or b):
                continue
            total += sum(
                e["seconds"] for e in (a, b)
                if e and e["status"] in ("pass", "fail", "unknown")
            )
            link = f"[{day}](aoc_cqkh42/year_{year}/day_{day:02}.py)"
            rows.append(f"| {link} | {cell(a)} | {cell(b)} |")
        if not rows:
            continue
        sections += [
            "<details>",
            f"<summary><b>{year}</b> — {len(rows)} day(s), total {fmt_seconds(total)}</summary>",
            "",
            "| Day | Part A | Part B |",
            "|---:|:---|:---|",
            *rows,
            "",
            "</details>",
            "",
        ]
    return badges, "\n".join(sections).rstrip()


def replace_block(text: str, name: str, body: str) -> str:
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if start not in text:
        sys.exit(f"README is missing the {start} marker")
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{start}\n{body}\n{end}{tail}"


def cmd_readme(args) -> int:
    payload = json.loads(Path(args.results).read_text())
    badges, timings = render(payload)
    readme = ROOT / "README.md"
    text = readme.read_text()
    text = replace_block(text, "aoc-badges", badges)
    text = replace_block(text, "aoc-timings", timings)
    readme.write_text(text)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("sync", "bench"):
        p = sub.add_parser(name)
        p.add_argument("--years", type=int, nargs="*")
    sub.choices["sync"].add_argument("--max-requests", type=int, default=40)
    sub.choices["sync"].add_argument("--delay", type=float, default=3.0)
    sub.choices["bench"].add_argument("--timeout", type=int, default=120)
    sub.choices["bench"].add_argument("--repeats", type=int, default=3)
    sub.choices["bench"].add_argument("--output", default="bench.json")
    p = sub.add_parser("readme")
    p.add_argument("--results", default="bench.json")
    args = parser.parse_args()
    return {"sync": cmd_sync, "bench": cmd_bench, "readme": cmd_readme}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
