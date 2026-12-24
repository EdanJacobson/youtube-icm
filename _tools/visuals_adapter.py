#!/usr/bin/env python3
"""Multi-provider free-tier cloud visuals waterfall (no local GPU required).

Providers tried in `auto` mode:
  1. cloudflare   (free 10k neurons/day, FLUX.1-schnell; needs CF_ACCOUNT_ID + CF_API_TOKEN)
  2. huggingface  (FLUX.1-schnell; needs HF_TOKEN with credits/PRO)
  3. pollinations (opportunistic anonymous endpoint; skips cleanly on 402/503)
  4. aihorde      (100% free crowdsourced GPUs; works anonymously with key '0000000000' or AIHORDE_API_KEY)
  5. stub         (1920x1080 Pillow storyboard card fallback)

Reads optional keys from environment variables or a local `.env` file in workspace root.
Preserves existing good shots when `--only-fallback` is passed.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import textwrap
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

PALETTES = [
    ("#1E3A5F", "#F4C95D"),
    ("#2D6A4F", "#FFE66D"),
    ("#3D405B", "#F2CC8F"),
    ("#264653", "#E9C46A"),
    ("#4A4E69", "#F2E9E4"),
]
ROOT = Path(__file__).resolve().parent.parent


def load_dotenv() -> None:
    env_file = ROOT / ".env"
    if not env_file.is_file():
        return
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def save_resized_png(data: bytes, out_png: Path) -> bool:
    if len(data) < 4000:
        return False
    out_png.write_bytes(data)
    if HAS_PIL:
        with Image.open(out_png) as im:
            im = im.convert("RGB")
            fitted = ImageOps.fit(im, (1920, 1080), method=Image.Resampling.LANCZOS)
            fitted.save(out_png, "PNG")
    return True


def make_card(path: Path, shot: dict, idx: int) -> None:
    if not HAS_PIL:
        return
    bg, accent = PALETTES[idx % len(PALETTES)]
    img = Image.new("RGB", (1920, 1080), bg)
    draw = ImageDraw.Draw(img)
    draw.rectangle([36, 36, 1884, 1044], outline=accent, width=6)
    try:
        font_lg = ImageFont.truetype("arial.ttf", 52)
        font_md = ImageFont.truetype("arial.ttf", 34)
    except Exception:
        font_lg = ImageFont.load_default()
        font_md = ImageFont.load_default()
    draw.text((96, 90), f"{shot['id']}  |  {shot.get('motion', 'zoom_in')}  |  {shot['duration_sec']}s", fill=accent, font=font_lg)
    y = 280
    for line in textwrap.wrap(shot.get("narration_ref", ""), width=52)[:4]:
        draw.text((96, y), line, fill="#FFFFFF", font=font_lg)
        y += 72
    y = 660
    draw.text((96, y), "PROMPT PREVIEW:", fill=accent, font=font_md)
    y += 50
    for line in textwrap.wrap(shot["prompt"], width=78)[:5]:
        draw.text((96, y), line, fill="#E0E6ED", font=font_md)
        y += 46
    img.save(path, "PNG")


def try_cloudflare(prompt: str, out_png: Path) -> bool:
    acct = os.environ.get("CF_ACCOUNT_ID", "").strip()
    tok = os.environ.get("CF_API_TOKEN", "").strip()
    if not acct or not tok:
        return False
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    body = json.dumps({"prompt": prompt[:1000], "num_steps": 4}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        b64 = payload.get("result", {}).get("image", "")
        if not b64:
            return False
        return save_resized_png(base64.b64decode(b64), out_png)
    except Exception as e:
        print(f"    cloudflare failed: {e}")
        return False


def try_huggingface(prompt: str, out_png: Path) -> bool:
    tok = os.environ.get("HF_TOKEN", "").strip()
    if not tok:
        return False
    url = "https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell"
    body = json.dumps({"inputs": prompt[:1000]}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return save_resized_png(resp.read(), out_png)
    except Exception as e:
        print(f"    huggingface failed: {e}")
        return False


def try_pollinations(prompt: str, out_png: Path, seed: int) -> bool:
    encoded = urllib.parse.quote(prompt[:900], safe="")
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=1280&height=720&nologo=true&seed={seed}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (youtube-icm)"})
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            return save_resized_png(resp.read(), out_png)
    except Exception as e:
        print(f"    pollinations failed: {e}")
        return False


def try_aihorde(prompt: str, out_png: Path, max_wait_sec: int = 120) -> bool:
    api_key = os.environ.get("AIHORDE_API_KEY", "0000000000").strip() or "0000000000"
    headers = {
        "apikey": api_key,
        "Content-Type": "application/json",
        "Client-Agent": "youtube-icm:1.0:local",
    }
    payload = {
        "prompt": f"{prompt[:750]} ### text, watermark, logo, signature, scary, blurry, extra limbs, extra tail, extra wings",
        "params": {
            "width": 1024,
            "height": 576,
            "steps": 20,
            "cfg_scale": 7.0,
            "n": 1,
            "sampler_name": "k_euler_a",
        },
        "nsfw": False,
        "censor_nsfw": True,
        "r2": True,
    }
    try:
        req = urllib.request.Request(
            "https://aihorde.net/api/v2/generate/async",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            job = json.loads(resp.read().decode("utf-8"))
        job_id = job.get("id")
        if not job_id:
            print(f"    aihorde no job id: {job}")
            return False

        deadline = time.time() + max_wait_sec
        while time.time() < deadline:
            time.sleep(5)
            chk_req = urllib.request.Request(
                f"https://aihorde.net/api/v2/generate/check/{job_id}",
                headers={"Client-Agent": "youtube-icm:1.0:local"},
            )
            with urllib.request.urlopen(chk_req, timeout=20) as resp:
                status = json.loads(resp.read().decode("utf-8"))
            if status.get("done"):
                res_req = urllib.request.Request(
                    f"https://aihorde.net/api/v2/generate/status/{job_id}",
                    headers={"Client-Agent": "youtube-icm:1.0:local"},
                )
                with urllib.request.urlopen(res_req, timeout=30) as resp:
                    done = json.loads(resp.read().decode("utf-8"))
                gens = done.get("generations", [])
                if not gens:
                    return False
                img_ref = gens[0].get("img", "")
                if img_ref.startswith("http"):
                    with urllib.request.urlopen(img_ref, timeout=45) as r2:
                        return save_resized_png(r2.read(), out_png)
                return save_resized_png(base64.b64decode(img_ref), out_png)
            if status.get("faulted"):
                print("    aihorde job faulted")
                return False
        print(f"    aihorde timed out after {max_wait_sec}s (job {job_id})")
        return False
    except Exception as e:
        print(f"    aihorde failed: {e}")
        return False


def main() -> int:
    load_dotenv()
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--provider", default="auto", choices=["auto", "cloudflare", "huggingface", "pollinations", "aihorde", "stub"])
    ap.add_argument("--only-fallback", action="store_true", help="Keep already-generated non-fallback shots.")
    ap.add_argument("--only-ids", default="", help="Comma-separated shot IDs to regenerate.")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--horde-timeout", type=int, default=120)
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    shots = json.loads(Path(args.shots).read_text(encoding="utf-8"))
    man_path = out_dir / "visuals_manifest.json"
    existing = {}
    if man_path.is_file():
        for item in json.loads(man_path.read_text(encoding="utf-8")).get("shots", []):
            existing[item["id"]] = item

    only_set = {x.strip() for x in args.only_ids.split(",") if x.strip()}
    chain = (
        ["cloudflare", "huggingface", "pollinations", "aihorde"]
        if args.provider == "auto"
        else ([] if args.provider == "stub" else [args.provider])
    )

    manifest_shots = []
    for idx, s in enumerate(shots):
        sid = s["id"]
        png = out_dir / f"{sid}.png"
        prev = existing.get(sid, {})
        prev_status = prev.get("status", "")

        skip_keep = False
        if only_set and sid not in only_set:
            skip_keep = True
        elif args.only_fallback and prev_status not in ("", "fallback-card", "stub-card", "stub-png") and png.is_file():
            skip_keep = True

        if skip_keep and prev:
            print(f"  [{idx + 1}/{len(shots)}] {sid} -> kept ({prev_status})")
            manifest_shots.append(prev)
            continue

        chosen = None
        for prov in chain:
            print(f"  [{idx + 1}/{len(shots)}] {sid} trying {prov}...")
            ok = False
            if prov == "cloudflare":
                ok = try_cloudflare(s["prompt"], png)
            elif prov == "huggingface":
                ok = try_huggingface(s["prompt"], png)
            elif prov == "pollinations":
                ok = try_pollinations(s["prompt"], png, args.seed + idx)
            elif prov == "aihorde":
                ok = try_aihorde(s["prompt"], png, max_wait_sec=args.horde_timeout)
            if ok:
                chosen = prov
                break

        if not chosen:
            make_card(png, s, idx)
            chosen = "fallback-card"

        print(f"  [{idx + 1}/{len(shots)}] {sid} -> {png.name} ({chosen})")
        manifest_shots.append({
            "id": sid,
            "file": png.name,
            "duration_sec": s["duration_sec"],
            "motion": s["motion"],
            "status": chosen,
        })

    providers_used = sorted({m["status"] for m in manifest_shots})
    manifest = {
        "provider": args.provider if args.provider != "auto" else f"auto ({', '.join(providers_used)})",
        "resolution": "1920x1080",
        "shot_count": len(manifest_shots),
        "shots": manifest_shots,
    }
    man_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote visuals_manifest.json ({len(manifest_shots)} shots, used={providers_used})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
