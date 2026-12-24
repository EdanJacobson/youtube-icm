# 02_script - write visual-first episode script

One job: turn the approved concept into a read-aloud, visual-first script with speaker tags, SFX cues, and hook/hand-off timing.

## Inputs
- Working (this run): `../01_concept/output/concept.md`
- Reference (every run): `../../_shared/series-bible.md`
- Reference (every run): `../../_shared/audio-palette.md`
- Reference (every run): `../../_shared/coppa-quality-gate.md`
- Reference (every run): the single format file named in the concept under `../../_shared/formats/`

Do NOT load: `_shared/visual-style.md`, other format files, earlier runs.

## Process
1. Confirm `../01_concept/output/check.md` starts with `pass`; if not, stop immediately.
2. Draft the full script following the chosen format's Story Arc and word-count target.
3. Use clean line tags so downstream TTS and storyboard scripts can parse them:
   - `[HOOK]` at line 1 (matches `hook_visual`, no "Hi guys" or logo intro)
   - `NARRATOR: ...`, `PIP: ...`, `BRAMBLE: ...`
   - `[SFX: <name>]` and `[PAUSE 2.5s]` where needed (interactive mystery)
   - `[HANDOFF]` in the final 5–10 seconds
4. Save `stages/02_script/output/script.md`.
5. Run `python _tools/check_stage.py 02_script`.

## Outputs
- `script.md` -> `output/`
- `check.md` -> `output/`

## Check
`_tools/check_stage.py 02_script` checks word-count range for the format, presence of `[HOOK]` and `[HANDOFF]`, speaker-tag formatting, and bans forbidden CTAs ("subscribe", "buy", "comment below"), writing `output/check.md`.
