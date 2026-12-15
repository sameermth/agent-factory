#!/usr/bin/env python3
"""
Enterprise Phase-Gate Validator & State Machine Inspector (Google / Amazon / Netflix / Rubrik Standard).
Zero external dependencies (Python 3.9+ stdlib only) — portable across macOS, Linux, and Windows.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    IST = ZoneInfo("Asia/Kolkata")
except (ImportError, ZoneInfoNotFoundError):
    IST = timezone(timedelta(hours=5, minutes=30))
SCENARIO_TAG_RE = re.compile(r"@SC-\d{3,}")
AC_TAG_RE = re.compile(r"\bAC-\d{2,}\b")
INV_TAG_RE = re.compile(r"\bINV-\d{2,}\b")


def is_quiet_hours(now: datetime | None = None) -> bool:
    current = (now or datetime.now(IST)).astimezone(IST)
    return current.weekday() < 5 and 9 <= current.hour < 19


def state_dir_for(workspace: Path, slug: str) -> Path:
    return workspace / ".agents" / "state" / slug


def extract_scenario_tags(feature_path: Path) -> set[str]:
    if not feature_path.is_file():
        return set()
    return set(SCENARIO_TAG_RE.findall(feature_path.read_text(encoding="utf-8")))


def load_json(path: Path) -> tuple[dict | None, str | None]:
    if not path.is_file():
        return None, f"Missing required JSON artifact: {path}"
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except json.JSONDecodeError as exc:
        return None, f"Invalid JSON in {path}: {exc}"


def cmd_init(args: argparse.Namespace) -> int:
    sdir = state_dir_for(Path(args.workspace).resolve(), args.slug)
    sdir.mkdir(parents=True, exist_ok=True)
    state_file = sdir / "00_STATE.json"
    payload = {
        "slug": args.slug,
        "title": args.title or args.slug,
        "track": args.track,
        "current_phase": 1,
        "human_gate_1_approved": False,
        "human_gate_2_approved": False,
        "retry_count": 0,
        "max_retries": 3,
        "updated_at": datetime.now(IST).isoformat(timespec="seconds"),
    }
    state_file.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"OK: Initialized {state_file} (track={args.track})")
    return 0


def validate_design(sdir: Path) -> list[str]:
    errors: list[str] = []
    state, err = load_json(sdir / "00_STATE.json")
    track = (state or {}).get("track", "T2")
    if err:
        errors.append(err)

    prd = sdir / "01_PRD.md"
    if not prd.is_file():
        errors.append(f"Missing {prd.name}")
    else:
        text = prd.read_text(encoding="utf-8")
        if not AC_TAG_RE.search(text):
            errors.append("01_PRD.md must define measurable acceptance criteria tags (AC-01, AC-02, ...).")
        if "tenet" not in text.lower():
            errors.append("01_PRD.md must include Ordered Tenets for engineering trade-off resolution.")

    stories = sdir / "02_USER_STORIES.md"
    if not stories.is_file():
        errors.append(f"Missing {stories.name}")
    else:
        stext = stories.read_text(encoding="utf-8")
        if not INV_TAG_RE.search(stext):
            errors.append("02_USER_STORIES.md must define hard domain invariants (INV-01, ...).")

    feature = sdir / "02_ACCEPTANCE.feature"
    scenarios = extract_scenario_tags(feature)
    if not feature.is_file():
        errors.append(f"Missing {feature.name}")
    elif not scenarios:
        errors.append("02_ACCEPTANCE.feature must tag scenarios with @SC-001, @SC-002, ...")
    else:
        ftext = feature.read_text(encoding="utf-8").lower()
        if "scenario" not in ftext:
            errors.append("02_ACCEPTANCE.feature contains no Gherkin Scenario blocks.")

    if track in ("T2", "T3"):
        arch = sdir / "03_ARCH_SPEC.md"
        if not arch.is_file():
            errors.append("Missing 03_ARCH_SPEC.md (required for T2/T3 tracks).")
        else:
            atext = arch.read_text(encoding="utf-8").lower()
            for kw, label in [
                ("alternative", "Alternatives Rejected / Trade-Offs"),
                ("idempoten", "Idempotency & Concurrency strategy"),
                ("failure", "Failure-Mode & Blast-Radius analysis"),
            ]:
                if kw not in atext:
                    errors.append(f"03_ARCH_SPEC.md is missing mandatory section: {label}.")
            if track == "T3" and "expand" not in atext and "backward" not in atext:
                errors.append("T3 ARCH_CRITICAL 03_ARCH_SPEC.md must document zero-downtime Expand/Contract compatibility.")

        openapi = sdir / "openapi.yaml"
        if not openapi.is_file():
            errors.append("Missing openapi.yaml contract (required for T2/T3 tracks).")
        else:
            otext = openapi.read_text(encoding="utf-8")
            if "openapi:" not in otext or "paths:" not in otext:
                errors.append("openapi.yaml must declare valid `openapi:` and `paths:` root keys.")

        ux = sdir / "03_UX_FLOW.md"
        if not ux.is_file():
            errors.append("Missing 03_UX_FLOW.md (required for T2/T3 tracks; mark N/A inside if backend-only).")
        elif "data-testid" not in ux.read_text(encoding="utf-8").lower() and "backend-only" not in ux.read_text(encoding="utf-8").lower():
            errors.append("03_UX_FLOW.md must specify deterministic `data-testid` hooks (or state `backend-only`).")

        infra = sdir / "03_INFRA_SPEC.md"
        if not infra.is_file():
            errors.append("Missing 03_INFRA_SPEC.md (Amazon ORR spec required for T2/T3 tracks).")
        elif "rollback" not in infra.read_text(encoding="utf-8").lower():
            errors.append("03_INFRA_SPEC.md must document a <5-minute rollback procedure.")

    return errors


def validate_plan(sdir: Path) -> list[str]:
    errors = validate_design(sdir)
    board, err = load_json(sdir / "04_TASK_BOARD.json")
    if err:
        errors.append(err)
        return errors

    scenarios = extract_scenario_tags(sdir / "02_ACCEPTANCE.feature")
    mapped: set[str] = set()
    waves = (board or {}).get("waves", [])
    if not waves:
        errors.append("04_TASK_BOARD.json must define at least one execution wave.")

    for wave in waves:
        seen_files: dict[str, str] = {}
        for task in wave.get("tasks", []):
            tid = task.get("id", "UNKNOWN")
            for sc in task.get("mapped_scenarios", []):
                mapped.add(sc)
            for tf in task.get("target_files", []):
                if tf in seen_files:
                    errors.append(
                        f"Wave {wave.get('wave')} parallel write conflict on '{tf}' between {seen_files[tf]} and {tid}."
                    )
                seen_files[tf] = tid

    unmapped = sorted(scenarios - mapped)
    if unmapped:
        errors.append(f"04_TASK_BOARD.json is missing task coverage for scenarios: {', '.join(unmapped)}")
    return errors


def validate_bar_raiser(sdir: Path) -> list[str]:
    errors: list[str] = []
    review, err = load_json(sdir / "05_BAR_RAISER_REVIEW.json")
    if err:
        return [err]
    assert review is not None
    blocking = review.get("blocking_findings", [])
    if review.get("verdict") != "APPROVED":
        errors.append(f"Bar-Raiser verdict is '{review.get('verdict')}' (must be 'APPROVED').")
    if blocking:
        errors.append(f"Bar-Raiser has {len(blocking)} unresolved blocking finding(s).")
    return errors


def validate_qa(sdir: Path) -> list[str]:
    errors: list[str] = []
    qa, err = load_json(sdir / "06_QA_REPORT.json")
    if err:
        return [err]
    assert qa is not None
    if qa.get("status") != "PASS":
        errors.append(f"06_QA_REPORT.json status is '{qa.get('status')}' (must be 'PASS').")
    scenarios = extract_scenario_tags(sdir / "02_ACCEPTANCE.feature")
    covered = set((qa.get("scenario_coverage") or {}).keys())
    missing = sorted(scenarios - covered)
    if missing:
        errors.append(f"06_QA_REPORT.json is missing automated test coverage for: {', '.join(missing)}")
    for suite in qa.get("suites_executed", []):
        if suite.get("exit_code", 1) != 0 or suite.get("failed", 0) > 0:
            errors.append(f"Test suite '{suite.get('name')}' failed (exit_code={suite.get('exit_code')}).")
    return errors


def cmd_status(args: argparse.Namespace) -> int:
    sdir = state_dir_for(Path(args.workspace).resolve(), args.slug)
    now_ist = datetime.now(IST)
    qh = is_quiet_hours(now_ist)
    print(f"=== Enterprise Agent State: {args.slug} ===")
    print(f"Clock (IST)   : {now_ist.strftime('%a %Y-%m-%d %H:%M:%S %Z')} | Quiet Hours: {'ACTIVE (No Commits/GitHub Writes)' if qh else 'OPEN'}")
    if not sdir.is_dir():
        print(f"State Dir     : NOT FOUND ({sdir})")
        return 1
    state, _ = load_json(sdir / "00_STATE.json")
    if state:
        print(f"Track / Phase : {state.get('track')} | Phase {state.get('current_phase')} | Retries: {state.get('retry_count', 0)}/{state.get('max_retries', 3)}")
    artifacts = [
        "00_STATE.json", "01_PRD.md", "02_USER_STORIES.md", "02_ACCEPTANCE.feature",
        "03_ARCH_SPEC.md", "openapi.yaml", "03_UX_FLOW.md", "03_INFRA_SPEC.md",
        "04_TASK_BOARD.json", "05_BAR_RAISER_REVIEW.json", "06_QA_REPORT.json",
        "07_RELEASE_NOTES.md", "07_DEPLOY_AUDIT.json", "08_STORY_CLOSURE.md",
    ]
    present = [a for a in artifacts if (sdir / a).is_file()]
    print(f"Artifacts     : {len(present)}/{len(artifacts)} -> {', '.join(present) if present else 'none'}")
    return 0


def cmd_gate(args: argparse.Namespace) -> int:
    sdir = state_dir_for(Path(args.workspace).resolve(), args.slug)
    gate = args.gate
    errors: list[str] = []
    if gate == "design":
        errors = validate_design(sdir)
    elif gate == "plan":
        errors = validate_plan(sdir)
    elif gate == "bar-raiser":
        errors = validate_bar_raiser(sdir)
    elif gate == "qa":
        errors = validate_bar_raiser(sdir) + validate_qa(sdir)
    elif gate == "pre-release":
        errors = validate_design(sdir) + validate_bar_raiser(sdir) + validate_qa(sdir)
        if is_quiet_hours() and not args.allow_quiet_hours:
            errors.append(
                "Quiet Hours ACTIVE (Mon-Fri 09:00-19:00 IST): Do not commit, push, or dispatch GitHub releases until 19:00 IST."
            )

    if errors:
        print(f"GATE FAILED [{gate}] for slug='{args.slug}':", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(f"GATE PASSED [{gate}] for slug='{args.slug}'")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Enterprise Agent Phase-Gate Validator")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Initialize .agents/state/<slug>/00_STATE.json")
    p_init.add_argument("--slug", required=True)
    p_init.add_argument("--track", choices=["T1", "T2", "T3"], default="T2")
    p_init.add_argument("--title", default="")
    p_init.add_argument("--workspace", default=".")

    p_status = sub.add_parser("status", help="Show phase & quiet-hours status for <slug>")
    p_status.add_argument("--slug", required=True)
    p_status.add_argument("--workspace", default=".")

    for gate_name in ("design", "plan", "bar-raiser", "qa", "pre-release"):
        pg = sub.add_parser(gate_name, help=f"Validate {gate_name} quality gate")
        pg.add_argument("--slug", required=True)
        pg.add_argument("--workspace", default=".")
        pg.add_argument("--allow-quiet-hours", action="store_true")
        pg.set_defaults(gate=gate_name)

    args = parser.parse_args()
    if args.cmd == "init":
        return cmd_init(args)
    if args.cmd == "status":
        return cmd_status(args)
    return cmd_gate(args)


if __name__ == "__main__":
    sys.exit(main())
