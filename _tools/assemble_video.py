#!/usr/bin/env python3
"""Assemble shot frames + VO into a 1080p H.264 MP4 via ffmpeg with Ken Burns motion."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


def find_bin(name: str) -> str | None:
    found = shutil.which(name)
    if found:
        return found
    local = Path.home() / "AppData" / "Local" / "Microsoft" / "WinGet" / "Packages"
    if local.is_dir():
        for p in local.rglob(f"{name}.exe"):
            return str(p)
    return None


def motion_filter(motion: str, frames: int) -> str:
    # Smooth 1920x1080 Ken Burns effect at 30fps
    if motion == "zoom_out":
        zp = f"zoompan=z='if(lte(zoom,1.0),1.12,max(1.001,zoom-0.0005))':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30"
    elif motion == "pan_right":
        zp = f"zoompan=z=1.10:d={frames}:x='(iw-iw/zoom)*on/{max(frames,1)}':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30"
    elif motion == "pan_left":
        zp = f"zoompan=z=1.10:d={frames}:x='(iw-iw/zoom)*(1-on/{max(frames,1)})':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30"
    elif motion == "gentle_drift":
        zp = f"zoompan=z='min(zoom+0.00025,1.08)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30"
    else:  # zoom_in
        zp = f"zoompan=z='min(zoom+0.00045,1.12)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30"
    return f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,{zp},format=yuv420p"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--visuals", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    out_mp4 = Path(args.out)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    shots = json.loads(Path(args.shots).read_text(encoding="utf-8"))
    audio_path = Path(args.audio)
    audio = json.loads(audio_path.read_text(encoding="utf-8"))
    visuals_path = Path(args.visuals)
    visuals = json.loads(visuals_path.read_text(encoding="utf-8"))

    ffmpeg = find_bin("ffmpeg")
    vo_file = audio_path.parent / audio.get("vo_full", "") if audio.get("vo_full") else None
    has_vo = bool(vo_file and vo_file.is_file())
    vis_map = {v["id"]: visuals_path.parent / v["file"] for v in visuals.get("shots", [])}
    all_pngs = all(vis_map.get(s["id"], Path()).suffix.lower() == ".png" and vis_map[s["id"]].is_file() for s in shots)

    total_shot_sec = round(sum(float(s["duration_sec"]) for s in shots), 2)
    target_sec = float(audio.get("total_duration_sec", total_shot_sec)) if has_vo else total_shot_sec
    can_render = bool(ffmpeg and has_vo and all_pngs and not args.dry_run)

    if can_render:
        scale = target_sec / total_shot_sec if total_shot_sec > 0 else 1.0
        clips_dir = out_mp4.parent / "_clips"
        clips_dir.mkdir(parents=True, exist_ok=True)
        concat_lines = []
        for s in shots:
            dur = max(2.0, round(float(s["duration_sec"]) * scale, 2))
            frames = int(round(dur * 30))
            clip = clips_dir / f"{s['id']}.mp4"
            vf = motion_filter(s.get("motion", "zoom_in"), frames)
            subprocess.run(
                [ffmpeg, "-y", "-loop", "1", "-i", str(vis_map[s["id"]]),
                 "-vf", vf, "-t", str(dur),
                 "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30",
                 str(clip)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            concat_lines.append(f"file '{clip.resolve().as_posix()}'")

        concat_txt = out_mp4.parent / "_concat.txt"
        concat_txt.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")
        silent_mp4 = out_mp4.parent / "_silent.mp4"
        subprocess.run(
            [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
             "-c", "copy", str(silent_mp4)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            [ffmpeg, "-y", "-i", str(silent_mp4), "-i", str(vo_file),
             "-af", "loudnorm=I=-14:TP=-1.0:LRA=11",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
             str(out_mp4)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        concat_txt.unlink(missing_ok=True)
        silent_mp4.unlink(missing_ok=True)
        shutil.rmtree(clips_dir, ignore_errors=True)

    manifest = {
        "mode": "rendered" if can_render else "dry-run",
        "ffmpeg_available": bool(ffmpeg),
        "resolution": "1920x1080",
        "codec": "libx264 / aac (-14 LUFS)",
        "duration_sec": round(target_sec, 2),
        "shot_count": len(shots),
        "audio_mode": audio.get("mode"),
        "visuals_provider": visuals.get("provider"),
        "target_file": out_mp4.name,
        "size_bytes": out_mp4.stat().st_size if (can_render and out_mp4.exists()) else 0,
    }
    (out_mp4.parent / "assembly_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote assembly_manifest.json (mode={manifest['mode']}, ~{manifest['duration_sec']}s, size={manifest['size_bytes']} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
