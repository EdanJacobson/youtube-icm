# Kids Animated Stories — ICM Workspace

An autonomous ICM pipeline that turns a story seed into an unlisted, COPPA-compliant animated kids YouTube video (ages 4–8) across three formats: moral fables, interactive mysteries, and calm bedtime stories.

## Where things live

| Folder | What it holds |
|---|---|
| `stages/` | the 8-stage production pipeline, in execution order |
| `_shared/` | factory: series bible, 3 format profiles, visual/audio rules, COPPA & quality gate |
| `_templates/` | blank starters: every new episode is a copy of `_templates/episode/` |
| `_tools/` | Python & CLI scripts: `links.py`, `index.py`, `check_stage.py`, `tts_edge.py`, `assemble_video.py`, `youtube_upload.py` |
| `episodes/` | record library of episodes; `_index.md` is generated, never hand-edited |
| `setup/` | one-time channel, voice, and free-tier API configuration |

## Route by what just happened

| If | Go to | Then stop at |
|---|---|---|
| setting up for the first time | [setup/questionnaire.md](setup/questionnaire.md) | answers written to `_shared/` |
| starting a new episode | copy `_templates/episode/` to `episodes/<id>-<slug>/`, then open [01_concept](stages/01_concept/CONTEXT.md) | `check.md` = `pass` |
| a stage passed its check | next numbered folder in `stages/` | that stage's `check.md` |
| a stage wrote `fail: <why>` | fix that stage's output in place and re-run its check | `check.md` = `pass` |
| asked for status | scan `stages/*/output/` and `episodes/_index.md` | report what exists on disk |
| checking broken links | run `python -I _tools/links.py` | zero unresolved paths |

## The one rule

Nothing moves to the next stage until the current stage's `check.md` starts with `pass`. Final uploads always default to `unlisted` with `selfDeclaredMadeForKids: true`.
