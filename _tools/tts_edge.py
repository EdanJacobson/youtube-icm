#!/usr/bin/env python3
"""Free-tier voiceover generator using edge-tts with automatic dry-run fallback.

Usage:
    python _tools/tts_edge.py --script stages/02_script/output/script.md --out stages/04_audio/output/
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

VOICE_MAP = {
    "NARRATOR": ("en-US-AriaNeural", "-5%", "+0Hz"),
    "PIP": ("en-US-AnaNeural", "+0%", "+8Hz"),
    "BRAMBLE": ("en-US-ChristopherNeural", "-8%", "-4Hz"),
}
LINE_RE = re.compile(r"^(NARRATOR|PIP|BRAMBLE):\s*(.+)$")


def find_bin(name: str) -> str | None:
    found = shutil.which(name)
    if found:
        return found
    # Check common winget FFmpeg install path
    local = Path.home() / "AppData" / "Local" / "Microsoft" / "WinGet" / "Packages"
    if local.is_dir():
        for p in local.rglob(f"{name}.exe"):
            return str(p)
    return None


def probe_duration(path: Path, ffprobe: str | None) -> float | None:
    if not ffprobe or not path.exists():
        return None
    try:
        res = subprocess.run(
            [ffprobe, "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, check=True,
        )
        return round(float(res.stdout.strip()), 3)
    except Exception:
        return None


def parse_lines(script_text: str) -> list[dict]:
    segments = []
    idx = 1
    for raw in script_text.splitlines():
        line = raw.strip()
        m = LINE_RE.match(line)
        if m:
            speaker, spoken = m.group(1), m.group(2).strip()
            words = len(re.findall(r"\b\w+\b", spoken))
            est_sec = round(max(1.2, words / 2.2), 2)
            segments.append({
                "id": f"vo_{idx:03d}",
                "speaker": speaker,
                "text": spoken,
                "voice": VOICE_MAP[speaker][0],
                "est_duration_sec": est_sec,
            })
            idx += 1
    return segments


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    segments = parse_lines(Path(args.script).read_text(encoding="utf-8"))

    has_edge_tts = importlib.util.find_spec("edge_tts") is not None
    mode = "dry-run" if (args.dry_run or not has_edge_tts) else "edge-tts"
    ffprobe = find_bin("ffprobe")
    ffmpeg = find_bin("ffmpeg")

    vo_full = out_dir / "vo_full.mp3"
    if mode == "edge-tts":
        seg_dir = out_dir / "vo_segments"
        seg_dir.mkdir(parents=True, exist_ok=True)
        concat_lines = []
        for seg in segments:
            voice, rate, pitch = VOICE_MAP[seg["speaker"]]
            mp3 = seg_dir / f"{seg['id']}.mp3"
            subprocess.run(
                [sys.executable, "-m", "edge_tts",
                 "--voice", voice, f"--rate={rate}", f"--pitch={pitch}",
                 "--text", seg["text"], "--write-media", str(mp3)],
                check=True,
            )
            real_dur = probe_duration(mp3, ffprobe)
            if real_dur is not None:
                seg["duration_sec"] = real_dur
            else:
                seg["duration_sec"] = seg["est_duration_sec"]
            seg["file"] = str(mp3.relative_to(out_dir)).replace("\\", "/")
            concat_lines.append(f"file '{mp3.resolve().as_posix()}'")

        if ffmpeg:
            concat_txt = out_dir / "concat_list.txt"
            concat_txt.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")
            subprocess.run(
                [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                 "-c:a", "libmp3lame", "-q:a", "2", str(vo_full)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            concat_txt.unlink(missing_ok=True)

        total_sec = probe_duration(vo_full, ffprobe) or round(sum(s["duration_sec"] for s in segments), 2)
    else:
        total_sec = round(sum(s["est_duration_sec"] for s in segments), 2)

    manifest = {
        "mode": mode,
        "provider": "edge-tts (free tier)",
        "segment_count": len(segments),
        "total_duration_sec": total_sec,
        "vo_full": vo_full.name if (mode == "edge-tts" and vo_full.exists()) else "",
        "segments": segments,
    }
    (out_dir / "audio_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote audio_manifest.json ({len(segments)} segments, {total_sec}s, mode={mode})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
