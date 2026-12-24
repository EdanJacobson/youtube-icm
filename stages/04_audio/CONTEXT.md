# 04_audio - generate voiceover and timing manifest

One job: turn speaker lines in the script into free-tier voiceover audio (`edge-tts`) and record exact line durations.

## Inputs
- Working (this run): `../02_script/output/script.md`
- Reference (every run): `../../_shared/audio-palette.md`

Do NOT load: `_shared/visual-style.md`, `stages/03_storyboard/`, earlier runs.

## Process
1. Confirm `../02_script/output/check.md` starts with `pass`; if not, stop immediately.
2. Run `python _tools/tts_edge.py --script stages/02_script/output/script.md --out stages/04_audio/output/` (uses free `edge-tts` voices from `_shared/audio-palette.md`; passes `--dry-run` automatically if `edge-tts` is not installed yet).
3. Record exact segment list and total duration in `stages/04_audio/output/audio_manifest.json`.
4. Run `python _tools/check_stage.py 04_audio`.

## Outputs
- `audio_manifest.json` -> `output/`
- `vo_full.mp3` (or `vo_segments/` in dry-run) -> `output/`
- `check.md` -> `output/`

## Check
`_tools/check_stage.py 04_audio` verifies `audio_manifest.json` exists, every spoken segment is listed, and total duration is non-zero (plus audio file check when not in dry-run), writing `output/check.md`.
