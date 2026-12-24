# 07_packaging - thumbnail and COPPA metadata

One job: produce the thumbnail brief/asset and YouTube upload metadata (title, description, tags, Made-for-Kids and disclosure flags).

## Inputs
- Working (this run): `../01_concept/output/concept.md`
- Working (this run): `../06_assembly/output/assembly_manifest.json`
- Reference (every run): `../../_shared/visual-style.md`
- Reference (every run): `../../_shared/coppa-quality-gate.md`

Do NOT load: `stages/02_script/`, `stages/03_storyboard/`, earlier runs.

## Process
1. Confirm `../06_assembly/output/check.md` starts with `pass`; if not, stop immediately.
2. Write `stages/07_packaging/output/metadata.json` with:
   - `title` (<=70 chars, honest, parent-friendly, no clickbait caps spam)
   - `description` (warm parent summary + format/age range 4–8; no commercial CTAs)
   - `tags` (5–12 clean descriptive tags)
   - `selfDeclaredMadeForKids`: `true`
   - `privacyStatus`: `"unlisted"`
   - `containsSyntheticMedia`: boolean + short rationale
   - `thumbnail_prompt` (1 focal point, exaggerated friendly emotion, 0–2 words max, matching first 5 s)
3. Run `python _tools/check_stage.py 07_packaging`.

## Outputs
- `metadata.json` -> `output/`
- `check.md` -> `output/`

## Check
`_tools/check_stage.py 07_packaging` verifies title length, `selfDeclaredMadeForKids == true`, `privacyStatus == "unlisted"`, non-empty description/tags, and absence of banned clickbait/commercial terms, writing `output/check.md`.
