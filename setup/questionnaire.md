# Channel & Pipeline Setup Questionnaire

Fill this in once. After answering, write your choices into `_shared/series-bible.md`, `_shared/visual-style.md`, `_shared/audio-palette.md`, and local `.env` (never commit secrets).

## 1. Channel identity
- **Channel name:** (TBD)
- **Channel tagline (1 sentence for parents):** (TBD)
- **Default format rotation:** e.g. Mon `moral-fables`, Wed `interactive-mystery`, Fri `calm-bedtime`
- **Primary language:** English

## 2. Recurring cast (replace defaults in `_shared/series-bible.md`)
- **Main character name & species:** (default: *Pip the Curious Little Fox*)
- **Sidekick name & species:** (default: *Bramble the Gentle Owl*)
- **Setting:** (default: *Whispering Maple Woods*)

## 3. Free-tier tooling choices
- **TTS voice provider:** `edge-tts` (default, free) | `piper` (local) | `kokoro` (local)
- **Image generator:** `stub` (dry-run storyboard cards, $0) | `pollinations` (free) | `huggingface` (free tier token) | `comfyui` (local GPU)
- **Music & SFX source:** Local CC0/royalty-free files placed in `_shared/assets/music/` and `_shared/assets/sfx/`
- **Video assembly:** `ffmpeg` installed on `PATH`? (check with `ffmpeg -version`)

## 4. YouTube Data API v3 (for Stage 08)
- **OAuth client secrets path (local only, gitignored):** e.g. `client_secret.json`
- **Default privacy:** `unlisted` (locked until you choose to flip to `public`)
- **Audience setting:** `selfDeclaredMadeForKids: true` (locked)
- **Synthetic content disclosure:** verify per upload whether visuals/audio look realistic (stylized cartoons generally don't trigger realistic-synthetic labeling, but always confirm in YouTube Studio)
