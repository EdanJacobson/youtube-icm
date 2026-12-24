# Visual Style Guide (Locked Across All Episodes)

One home for art direction so every generated shot looks like it belongs to the same show.

## Core Style String (append to every shot prompt)
`whimsical 2D children's picture-book illustration, soft gouache and colored-pencil texture, rounded friendly shapes, warm expressive lighting, clean composition, 16:9 widescreen, no text, no watermarks, no extra limbs`

## Palette Rules
- **Daytime (`moral-fables` & `interactive-mystery`):** Golden sunlight yellows, warm teal accents, lush meadow greens, soft coral highlights.
- **Twilight/Night (`calm-bedtime`):** Deep indigo-blue skies, soft lavender shadows, gentle amber lantern glow, twinkling pale gold stars.
- **Contrast:** Keep foreground characters high-contrast against slightly softer, simpler backgrounds.

## Composition Rules
- **Resolution:** `1920x1080` (16:9).
- **Character consistency:** Always include the exact character `Prompt anchor` from `_shared/series-bible.md` verbatim whenever Pip or Bramble appears.
- **Zero baked-in text:** Never ask the image generator to render words or letters inside scene shots (add subtitles or title cards cleanly in `ffmpeg` if needed).
- **Thumbnail rules:**
  - Single main focal point filling 50–70% of frame.
  - Exaggerated clear emotion (wonder, surprise, joy, sleepy smile).
  - High contrast; 0–2 massive words max (or zero words for pre-readers).
  - Thumbnail MUST match an actual moment in the first 5 seconds of the video.

## Negative Prompt (when supported)
`text, watermark, signature, logo, photorealistic, scary, dark horror, distorted face, extra fingers, extra legs, blurry, cluttered background`
