# Audio Palette & Voiceover Rules (Free-Tier Defaults)

One home for voices, pacing, loudness, and sound-effect rules.

## Free-Tier Voiceover (`edge-tts`)
Default voices (Microsoft neural voices via `edge-tts`, zero API key):
- **Narrator (warm, storytelling):** `en-US-AriaNeural` (rate `-5%` for fables/mystery, `-15%` for bedtime)
- **Pip (young, bright, energetic):** `en-US-AnaNeural` (rate `+0%`, pitch `+8Hz`)
- **Bramble (calm, gentle):** `en-US-ChristopherNeural` (rate `-8%`, pitch `-4Hz`)

> Swap note: If you later upgrade to ElevenLabs, Gemini TTS, or local Kokoro/Piper, update only this table and `_tools/tts_edge.py`.

## Loudness & Mixing Targets
- **Master loudness:** `-14 LUFS` (YouTube standard), true peak `-1.0 dBTP`.
- **Music bed under VO:** `-20 dB` to `-24 dB` relative to voice (lower `-26 dB` for `calm-bedtime`).
- **No dead air:** Trim silence between lines to `0.25–0.45 s` (except intentional interactive countdown pauses of `2.0–3.0 s` in `interactive-mystery`).

## Royalty-Free Asset Shelves
Place only CC0 / YouTube Audio Library / verified royalty-free audio here:
- `_shared/assets/music/` (e.g., `playful-acoustic.mp3`, `gentle-mystery.mp3`, `soft-lullaby.mp3`)
- `_shared/assets/sfx/` (e.g., `pop.wav`, `whoosh.wav`, `chime.wav`, `footsteps.wav`, `owl-hoot.wav`)

Never use copyrighted music, TV clips, or unverified scraped sound effects.
