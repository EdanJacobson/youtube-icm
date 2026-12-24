# 01_concept - pick format and original story seed

One job: create an original, age-appropriate episode concept that matches one of the three formats and does not duplicate an earlier episode.

## Inputs
- Reference (every run): `../../_shared/series-bible.md`
- Reference (every run): `../../_shared/coppa-quality-gate.md`
- Reference (every run): `../../_shared/formats/moral-fables.md` (when format is `moral-fables`)
- Reference (every run): `../../_shared/formats/interactive-mystery.md` (when format is `interactive-mystery`)
- Reference (every run): `../../_shared/formats/calm-bedtime.md` (when format is `calm-bedtime`)
- Working (this run): `../../episodes/_index.md` (to avoid repeating recent topics)

Do NOT load: other stages' folders, `_shared/visual-style.md`, `_shared/audio-palette.md`, earlier episode scripts.

## Process
1. If `episodes/_index.md` is missing, run `python -I _tools/index.py episodes`.
2. Choose one `format` (`moral-fables`, `interactive-mystery`, or `calm-bedtime`), rotating evenly across recent episodes unless the user specifies one.
3. Read that single format guide and propose one original concept: `episode_id`, `slug`, `format`, `working_title`, `hook_visual` (first 5 seconds), `core_takeaway`, `logline` (2 sentences max), `handoff_tease` (last 5 seconds).
4. Write `stages/01_concept/output/concept.md` with YAML frontmatter (`episode_id`, `slug`, `format`, `status: drafted`).
5. Run `python _tools/check_stage.py 01_concept` to validate frontmatter, format validity, required sections, and non-duplication.

## Outputs
- `concept.md` -> `output/`
- `check.md` -> `output/`

## Check
`_tools/check_stage.py 01_concept` checks required YAML fields, valid format slug, required sections, and unique slug vs. `episodes/_index.md`, writing `output/check.md` (first line `pass` or `fail: <why>`). A fail stops the run here.
