# 08_publish - upload unlisted to YouTube

One job: upload the finished MP4 to YouTube via Data API v3 as `unlisted` (`selfDeclaredMadeForKids: true`) and log the result into the episode's record folder.

## Inputs
- Working (this run): `../01_concept/output/concept.md`
- Working (this run): `../06_assembly/output/assembly_manifest.json`
- Working (this run): `../07_packaging/output/metadata.json`
- Reference (every run): `../../_shared/coppa-quality-gate.md`

Do NOT load: `stages/02_script/` through `stages/05_visuals/`, `_shared/visual-style.md`.

## Process
1. Confirm `../07_packaging/output/check.md` starts with `pass`; if not, stop immediately.
2. Run `python _tools/youtube_upload.py --video stages/06_assembly/output/episode.mp4 --metadata stages/07_packaging/output/metadata.json --out stages/08_publish/output/upload_result.json` (automatically performs a safe `--dry-run` if `client_secret.json` / OAuth token is not yet configured).
3. Update `episodes/<id>-<slug>/CONTEXT.md` frontmatter (`status:` and `youtube_url:`) and run `python -I _tools/index.py episodes`.
4. Run `python _tools/check_stage.py 08_publish`.

## Outputs
- `upload_result.json` -> `output/`
- `check.md` -> `output/`

## Check
`_tools/check_stage.py 08_publish` confirms `upload_result.json` exists, enforces `privacyStatus == "unlisted"` and `selfDeclaredMadeForKids == true`, and logs either `dry-run` or `uploaded` with video ID/URL, writing `output/check.md`.
