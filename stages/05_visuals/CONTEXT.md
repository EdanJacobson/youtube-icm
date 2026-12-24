# 05_visuals - generate consistent shot frames

One job: generate one 1920x1080 image per shot in `shots.json` using the configured free-tier provider (or labeled storyboard-card fallback for zero-cost dry runs).

## Inputs
- Working (this run): `../03_storyboard/output/shots.json`
- Reference (every run): `../../_shared/visual-style.md`

Do NOT load: `stages/02_script/`, `stages/04_audio/`, earlier runs.

## Process
1. Confirm `../03_storyboard/output/check.md` starts with `pass`; if not, stop immediately.
2. Choose one free-tier cloud option (no local GPU required):
   - **API waterfall (fully autonomous):** Run `python _tools/visuals_adapter.py --shots stages/03_storyboard/output/shots.json --out stages/05_visuals/output/ --provider auto --only-fallback` (tries Cloudflare Workers AI → Hugging Face → Pollinations → AI Horde → Pillow fallback card).
   - **Free Cloud GPU notebook (best quality & optional LoRA):** Upload `shots.json` to `_tools/cloud_gpu_render.ipynb` on Kaggle (free T4 x2) or Google Colab (free T4), download `visuals_output.zip`, and unzip into `stages/05_visuals/output/`.
3. Keep exact shot filenames matching `shot.id` (`shot_01.png`, `shot_02.png`, ...).
4. Write `stages/05_visuals/output/visuals_manifest.json`.
5. Run `python _tools/check_stage.py 05_visuals`.

## Outputs
- `shot_*.png` -> `output/`
- `visuals_manifest.json` -> `output/`
- `check.md` -> `output/`

## Check
`_tools/check_stage.py 05_visuals` confirms every shot ID in `shots.json` has a matching file in `output/` and `visuals_manifest.json` is valid, writing `output/check.md`.
