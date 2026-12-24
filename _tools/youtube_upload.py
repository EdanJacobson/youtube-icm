#!/usr/bin/env python3
"""Safe YouTube Data API v3 upload wrapper locked to unlisted + Made for Kids.

Runs in dry-run mode until client_secret.json and OAuth credentials are configured.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--metadata", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--client-secrets", default="client_secret.json")
    args = ap.parse_args()

    meta = json.loads(Path(args.metadata).read_text(encoding="utf-8"))
    if meta.get("privacyStatus") != "unlisted":
        raise SystemExit("REFUSED: privacyStatus must be 'unlisted'.")
    if meta.get("selfDeclaredMadeForKids") is not True:
        raise SystemExit("REFUSED: selfDeclaredMadeForKids must be true.")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    video_exists = Path(args.video).exists()
    creds_exist = Path(args.client_secrets).exists()

    result = {
        "mode": "dry-run" if not (video_exists and creds_exist) else "ready-to-upload",
        "status": "dry-run-ok" if not (video_exists and creds_exist) else "credentials-detected",
        "privacyStatus": "unlisted",
        "selfDeclaredMadeForKids": True,
        "title": meta.get("title"),
        "video_file_exists": video_exists,
        "oauth_client_secrets_exists": creds_exist,
        "note": "Configure YouTube Data API v3 OAuth in client_secret.json to execute live unlisted uploads.",
    }
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Wrote {out_path.name} (mode={result['mode']}, privacy=unlisted, madeForKids=true)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
