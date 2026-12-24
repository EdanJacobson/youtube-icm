# 03_storyboard - convert script to locked shots

One job: split the script into timed shots with exact character anchors and image prompts ready for free-tier generation.

## Inputs
- Working (this run): `../02_script/output/script.md`
- Reference (every run): `../../_shared/series-bible.md`
- Reference (every run): `../../_shared/visual-style.md`
- Reference (every run): the single format file matching this episode under `../../_shared/formats/`

Do NOT load: `_shared/audio-palette.md`, other stages' references, earlier runs.

## Process
1. Confirm `../02_script/output/check.md` starts with `pass`; if not, stop immediately.
2. Break the script into sequential shots matching the format's shot-count range (JSON array in `shots.json`).
3. Each shot object must contain: `id` (`shot_01`, ...), `duration_sec`, `motion` (`zoom_in` | `zoom_out` | `pan_left` | `pan_right` | `gentle_drift`), `characters` (list), `narration_ref`, `sfx` (list), `prompt` (must include verbatim character anchors from `series-bible.md` when Pip/Bramble appear, plus the core style string from `visual-style.md`).
4. Never request text/words inside scene shot prompts.
5. Save `stages/03_storyboard/output/shots.json` and a human-readable `stages/03_storyboard/output/storyboard.md`.
6. Run `python _tools/check_stage.py 03_storyboard`.

## Outputs
- `shots.json` -> `output/`
- `storyboard.md` -> `output/`
- `check.md` -> `output/`

## Check
`_tools/check_stage.py 03_storyboard` validates JSON schema, shot count vs. format, positive durations, character anchor inclusion, and absence of banned prompt terms ("text", "watermark", "logo"), writing `output/check.md`.
