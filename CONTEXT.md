# Pipeline Map — Kids Animated Stories (Ages 4–8)

This workspace uses **one shared 8-stage pipeline** serving **three video formats** defined in `_shared/formats/`. Every episode selects exactly one `format:` in its brief; stages read only that format file plus their own inputs.

## Formats (pick one per episode)

| Format slug | Best for | Target length | Pacing |
|---|---|---|---|
| `moral-fables` | Social-emotional learning, growth & parental trust | 4–6 min | 3–5 s visual change |
| `interactive-mystery` | Active counting/choice engagement & high AVD | 4–7 min | 2.5–4 s visual change + pause beats |
| `calm-bedtime` | Low-stimulation sleep playlists & lowest compute cost | 6–10 min | 6–10 s gentle visual change |

## Execution order

| Stage | Job | Check type |
|---|---|---|
| [01_concept](stages/01_concept/CONTEXT.md) | Pick format, moral/hook, and original logline | script + model rubric |
| [02_script](stages/02_script/CONTEXT.md) | Write visual-first script with hook & audio cues | script (word count, cues, safety) |
| [03_storyboard](stages/03_storyboard/CONTEXT.md) | Break script into shots with locked style/character prompts | script (shot timing & anchors) |
| [04_audio](stages/04_audio/CONTEXT.md) | Generate VO (free tier), attach SFX/music cues, measure duration | script (audio files + loudness) |
| [05_visuals](stages/05_visuals/CONTEXT.md) | Generate shot images (free tier/local or stub fallback) | script (1 file per shot, resolution) |
| [06_assembly](stages/06_assembly/CONTEXT.md) | Render 1080p MP4 via `ffmpeg` (Ken Burns motion + audio mix) | script (MP4 exists, duration, `-14 LUFS`) |
| [07_packaging](stages/07_packaging/CONTEXT.md) | Thumbnail brief/image + title, description, tags, disclosures | script (COPPA & metadata rules) |
| [08_publish](stages/08_publish/CONTEXT.md) | Upload to YouTube as `unlisted` (`Made for Kids = true`) | script (API response or dry-run log) |

## Free-tier stack defaults

- **Text/reasoning:** Active agent or Gemini API free tier
- **Voiceover:** `edge-tts` (Python, free, no API key) — swappable later in `_shared/audio-palette.md`
- **Visuals:** Local/free-tier image provider configured in `setup/questionnaire.md`, with `ffmpeg` storyboard-card fallback for zero-cost dry runs
- **Video assembly:** Local `ffmpeg` (Ken Burns pan/zoom, crossfades, audio normalization)
- **Upload:** YouTube Data API v3 (free daily quota; `unlisted` by default)
