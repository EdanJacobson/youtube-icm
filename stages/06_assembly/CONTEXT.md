# 06_assembly - render final 1080p MP4

One job: combine shot frames, smooth Ken Burns motion, crossfades, and voiceover audio into a `-14 LUFS` 1080p H.264 MP4 using `ffmpeg`.

## Inputs
- Working (this run): `../03_storyboard/output/shots.json`
- Working (this run): `../04_audio/output/audio_manifest.json`
- Working (this run): `../05_visuals/output/visuals_manifest.json`
- Reference (every run): `../../_shared/audio-palette.md`

Do NOT load: `stages/01_concept/`, `stages/02_script/`, `_shared/series-bible.md`.

## Process
1. Confirm `03_storyboard`, `04_audio`, and `05_visuals` all have `check.md` starting with `pass`; if any fail, stop.
2. Run `python _tools/assemble_video.py --shots stages/03_storyboard/output/shots.json --audio stages/04_audio/output/audio_manifest.json --visuals stages/05_visuals/output/visuals_manifest.json --out stages/06_assembly/output/episode.mp4`.
3. Write `stages/06_assembly/output/assembly_manifest.json` (duration, resolution, codec, mode).
4. Run `python _tools/check_stage.py 06_assembly`.

## Outputs
- `episode.mp4` (or dry-run plan when `ffmpeg` is absent) -> `output/`
- `assembly_manifest.json` -> `output/`
- `check.md` -> `output/`

## Check
`_tools/check_stage.py 06_assembly` checks `assembly_manifest.json` exists and (when rendered) confirms `episode.mp4` is non-empty and matches target duration tolerance, writing `output/check.md`.
