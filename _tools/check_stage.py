#!/usr/bin/env python3
"""Deterministic stage checker for the Kids Animated Stories ICM pipeline.

Usage:
    python _tools/check_stage.py 01_concept
Writes stages/<stage>/output/check.md with first line `pass` or `fail: <why>`.
Exit code 0 on pass, 1 on fail.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGES = ROOT / "stages"

VALID_FORMATS = {"moral-fables", "interactive-mystery", "calm-bedtime"}
FORMAT_WORDS = {
    "moral-fables": (450, 850),
    "interactive-mystery": (450, 950),
    "calm-bedtime": (600, 1150),
}
FORMAT_SHOTS = {
    "moral-fables": (14, 28),
    "interactive-mystery": (16, 32),
    "calm-bedtime": (12, 24),
}
BANNED_SCRIPT_TERMS = ["subscribe", "like and subscribe", "buy now", "comment below", "click the link"]
BANNED_PROMPT_TERMS = ["watermark", "logo", "signature"]


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    meta: dict[str, str] = {}
    for line in parts[1].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta


def write_check(stage_out: Path, passed: bool, message: str) -> int:
    stage_out.mkdir(parents=True, exist_ok=True)
    first = "pass" if passed else f"fail: {message}"
    (stage_out / "check.md").write_text(f"{first}\n\n{message}\n", encoding="utf-8")
    print(f"[{stage_out.parent.name}] {first}")
    return 0 if passed else 1


def check_01_concept(out: Path) -> tuple[bool, str]:
    f = out / "concept.md"
    if not f.exists() or not f.read_text(encoding="utf-8").strip():
        return False, "missing or empty concept.md"
    text = f.read_text(encoding="utf-8")
    meta = parse_frontmatter(text)
    for key in ("episode_id", "slug", "format"):
        if not meta.get(key):
            return False, f"concept.md frontmatter missing '{key}'"
    if meta["format"] not in VALID_FORMATS:
        return False, f"invalid format '{meta['format']}', expected one of {sorted(VALID_FORMATS)}"
    for section in ("hook_visual", "core_takeaway", "logline", "handoff_tease"):
        if section not in text.lower():
            return False, f"concept.md missing '{section}'"
    return True, f"valid {meta['format']} concept ({meta['episode_id']}-{meta['slug']})"


def check_02_script(out: Path) -> tuple[bool, str]:
    concept_f = STAGES / "01_concept" / "output" / "concept.md"
    if not concept_f.exists():
        return False, "missing upstream 01_concept/output/concept.md"
    fmt = parse_frontmatter(concept_f.read_text(encoding="utf-8")).get("format", "")
    f = out / "script.md"
    if not f.exists():
        return False, "missing script.md"
    text = f.read_text(encoding="utf-8")
    low = text.lower()
    if "[hook]" not in low:
        return False, "script.md missing [HOOK] marker"
    if "[handoff]" not in low:
        return False, "script.md missing [HANDOFF] marker"
    if not re.search(r"^(NARRATOR|PIP|BRAMBLE):", text, re.MULTILINE):
        return False, "script.md missing speaker tags (NARRATOR:, PIP:, or BRAMBLE:)"
    for term in BANNED_SCRIPT_TERMS:
        if term in low:
            return False, f"script.md contains banned CTA term: '{term}'"
    words = len(re.findall(r"\b\w+\b", text))
    lo, hi = FORMAT_WORDS.get(fmt, (400, 1200))
    if not (lo <= words <= hi):
        return False, f"word count {words} outside {lo}-{hi} for format '{fmt}'"
    return True, f"script ok ({words} words, format={fmt})"


def check_03_storyboard(out: Path) -> tuple[bool, str]:
    concept_f = STAGES / "01_concept" / "output" / "concept.md"
    fmt = parse_frontmatter(concept_f.read_text(encoding="utf-8")).get("format", "") if concept_f.exists() else ""
    f = out / "shots.json"
    if not f.exists():
        return False, "missing shots.json"
    try:
        shots = json.loads(f.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return False, f"invalid shots.json: {e}"
    if not isinstance(shots, list) or not shots:
        return False, "shots.json must be a non-empty list"
    lo, hi = FORMAT_SHOTS.get(fmt, (10, 35))
    if not (lo <= len(shots) <= hi):
        return False, f"shot count {len(shots)} outside {lo}-{hi} for format '{fmt}'"
    for i, s in enumerate(shots, 1):
        for k in ("id", "duration_sec", "motion", "prompt"):
            if k not in s:
                return False, f"shot #{i} missing '{k}'"
        if not isinstance(s["duration_sec"], (int, float)) or s["duration_sec"] <= 0:
            return False, f"shot {s['id']} has invalid duration_sec"
        p_low = str(s["prompt"]).lower()
        for bad in BANNED_PROMPT_TERMS:
            if bad in p_low:
                return False, f"shot {s['id']} prompt contains '{bad}'"
    return True, f"storyboard ok ({len(shots)} shots)"


def check_04_audio(out: Path) -> tuple[bool, str]:
    f = out / "audio_manifest.json"
    if not f.exists():
        return False, "missing audio_manifest.json"
    data = json.loads(f.read_text(encoding="utf-8"))
    segs = data.get("segments", [])
    if not segs:
        return False, "audio_manifest.json has no segments"
    if data.get("total_duration_sec", 0) <= 0:
        return False, "audio_manifest.json total_duration_sec must be > 0"
    return True, f"audio manifest ok ({len(segs)} segments, mode={data.get('mode', 'unknown')})"


def check_05_visuals(out: Path) -> tuple[bool, str]:
    shots_f = STAGES / "03_storyboard" / "output" / "shots.json"
    man_f = out / "visuals_manifest.json"
    if not shots_f.exists() or not man_f.exists():
        return False, "missing shots.json or visuals_manifest.json"
    shots = json.loads(shots_f.read_text(encoding="utf-8"))
    man = json.loads(man_f.read_text(encoding="utf-8"))
    items = {item["id"]: item for item in man.get("shots", [])}
    missing = [s["id"] for s in shots if s["id"] not in items]
    if missing:
        return False, f"missing visuals for shots: {missing[:5]}"
    return True, f"visuals manifest ok ({len(items)} shots, provider={man.get('provider', 'unknown')})"


def check_06_assembly(out: Path) -> tuple[bool, str]:
    f = out / "assembly_manifest.json"
    if not f.exists():
        return False, "missing assembly_manifest.json"
    data = json.loads(f.read_text(encoding="utf-8"))
    mode = data.get("mode", "dry-run")
    if mode == "rendered":
        mp4 = out / "episode.mp4"
        if not mp4.exists() or mp4.stat().st_size == 0:
            return False, "mode=rendered but episode.mp4 is missing or empty"
    return True, f"assembly ok (mode={mode}, duration={data.get('duration_sec', 0)}s)"


def check_07_packaging(out: Path) -> tuple[bool, str]:
    f = out / "metadata.json"
    if not f.exists():
        return False, "missing metadata.json"
    m = json.loads(f.read_text(encoding="utf-8"))
    title = m.get("title", "")
    if not title or len(title) > 70:
        return False, f"title length must be 1-70 chars (got {len(title)})"
    if m.get("selfDeclaredMadeForKids") is not True:
        return False, "selfDeclaredMadeForKids must be true"
    if m.get("privacyStatus") != "unlisted":
        return False, "privacyStatus must be 'unlisted'"
    if not m.get("description") or not m.get("tags"):
        return False, "description and tags must be non-empty"
    if not m.get("thumbnail_prompt"):
        return False, "missing thumbnail_prompt"
    return True, f"metadata ok (title='{title}', unlisted, madeForKids=true)"


def check_08_publish(out: Path) -> tuple[bool, str]:
    f = out / "upload_result.json"
    if not f.exists():
        return False, "missing upload_result.json"
    r = json.loads(f.read_text(encoding="utf-8"))
    if r.get("privacyStatus") != "unlisted":
        return False, "upload privacyStatus must be 'unlisted'"
    if r.get("selfDeclaredMadeForKids") is not True:
        return False, "upload selfDeclaredMadeForKids must be true"
    return True, f"publish ok (mode={r.get('mode', 'unknown')}, status={r.get('status', 'ok')})"


CHECKS = {
    "01_concept": check_01_concept,
    "02_script": check_02_script,
    "03_storyboard": check_03_storyboard,
    "04_audio": check_04_audio,
    "05_visuals": check_05_visuals,
    "06_assembly": check_06_assembly,
    "07_packaging": check_07_packaging,
    "08_publish": check_08_publish,
}


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in CHECKS:
        print(f"Usage: python _tools/check_stage.py <{'|'.join(CHECKS)}>")
        return 2
    stage = sys.argv[1]
    out = STAGES / stage / "output"
    passed, msg = CHECKS[stage](out)
    return write_check(out, passed, msg)


if __name__ == "__main__":
    raise SystemExit(main())
