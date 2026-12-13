# Pixel game engine (learnAIwidAragorn)

Every learnAIwidAragorn video is a retro game: white dot-paper world, ink outlines, channel violet + a warm orange touch,
an original AI-bot hero, chiptune music and game sound effects. Pixel art is drawn on a 90x160 grid and scaled 12x to 1080x1920.

## Make a video
```
python kit/pixel/render.py episodes/<series>/<episode>.py out/<name>            # full mp4 (about 20 s per video)
python kit/pixel/render.py episodes/<series>/<episode>.py out/<name> --stills 1,8,15   # check frames first
```
Needs the Kokoro voice from lemo-opuscar (`--opuscar /path`), ffmpeg, Pillow, numpy. Voices are cached: only lines whose
text, speed or voice changed are re-voiced.

## Episode file
- `LINES = [(id, spoken, shown?), ...]`: `h0` = hook (big title on frame 1, no text box), `c1` = CTA (always
  "Learning, gamified. Come learn with us."). `shown` is the subtitle when it differs from what the voice says (5.5 vs "five point five").
- `draw(f, t, T)`: draw the frame at time t. `T.cur(t)`, `T.lt(id, t)`, `T.dur(id)`, `T.text[id]`.
- `SFX(T)`: `[(time, 'coin'|'jump'|'select'|'hit'|'powerup'|'wrong'|'whoosh'|'clear')]`. The level-clear jingle is moved
  automatically into the pause before the CTA voice; all effects and music dip under speech.
- Optional: `NAME`, `SPEED` (1.1-1.15), `LINE_SPEED`, `MOOD` ('bright' | 'tense'), `GAP`.

## Rules learned while building
- Subtitles go in the game text box at the top (`f.say`, y=200, 32 px); keep key content between y=220 and y=1500 (Instagram UI covers the bottom).
- Pixel-layer things (bots, blocks) sit under full-size panels: never put a sprite inside a panel; draw cards on the grid or use `chip_word`.
- No clouds over content (off by default). One idea per scene; something must move in every scene (packets, coins, karts, bars).
- Hooks: big shadowed title on frame 1. Mark illustrative numbers "(EXAMPLE)". Facts from live docs; news needs sources in the episode docstring.
- Original art only: genres are free, other games' characters, logos and exact looks are not.

## Game genre per topic (add new ones over time)
| Topic type | Genre | Example episode |
|---|---|---|
| Step-by-step process | Platformer | t1_transformer, ep02_first_call |
| X vs Y | VS fight (versus fighter genre) | ep09_pre_vs_post |
| Pick one of several | Character select | ep01_models |
| Quiz / myth vs fact | Quiz show | ep05_stop_reasons |
| Limits, memory, stacking cost | Falling blocks | ep04_tokens |
| Checkpoints / carry state | Obstacle course (blocky-world genre) | ep03_messages |
| Speed, news, races | Racing | ep06_streaming, n1_gpt63_astra |
| Roles, equipping | RPG class select | ep07_system_prompts |
| Defending against bad actions | Run-and-gun (side-scrolling shooter genre) | ep08_hooks_vs_prompts |
| Missions, architecture, use cases | Open-world city (missions genre) | ep10_smarter_not_bigger |
| Secret signals, security, AI-to-AI | Space shooter setting | n2_neuralese |
| Building agents, skills | Crafting | (style frame only) |
| Safety layers | Tower defense | (style frame only) |
