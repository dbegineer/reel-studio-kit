# reel-studio-kit

Brand kit + reusable code for Aragon's Instagram reels, used by the **reel-studio** Claude skill.
Videos are rendered with [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) (films made with it are yours to post).

| Channel | Niche | Audio | Template |
|---|---|---|---|
| learnaiwidaragorn | what Aragon learns about AI + AI news | English voiceover (Kokoro, offline) + synth score | explainer |
| smoothsaint-mystic | **only Aragon's own songs** (devotional EDM/trance) | his MP3, his chosen start → end | mood (cosmic) |
| smoothsaint | his favourite Hindi & English songs | none in the render; song added in the Instagram app | mood (sunset/image) |
| stringsoflife | motivational quote videos (English) | none or his music; IG library | mood (calm/light/image) |

```
channels.json          per-channel brand: accent colours, icon/logo, CTA card text, caption language, base hashtags
NICHES.md              what performs in each niche (vidIQ outlier research), hook formulas, styles, rules
channels/<id>/         icon.png (round, corner/CTA) · logo.png (full)
kit/setup.sh           one-time: clone lemo-opuscar, install render (+ voice) deps
kit/new_film.sh        make a film folder from a template:  sh kit/new_film.sh <slug> <explainer|mood> <channel>
kit/brand.js           corner icon, progress bar, voice-synced subtitles, CTA card (reads channels.json)
kit/engine.vertical.js Dark Tech Keynote engine at 1080x1920 (+ Devanagari/serif font families)
kit/timing.py          lines.json + voice durations → timing.json (every visual cue keys off this)
kit/mix.py             VO + ducked bed (synth score | his track from a start time | silent) + foley → WAV (~-14 LUFS)
kit/bpm.py             tempo + first-beat offset of a song section (numpy only)
kit/cover.py           1080x1920 cover from a still: blurred frame + big title + icon; Hindi/Latin mixed text
kit/analyze_video.py   style fingerprint of a sample video: pacing, cuts, palette, light, audio type, tempo, loudness + hook/sheet images
RESEARCH.md            research sources: vidIQ and free/near-free alternatives (Apify, YouTube Data API, TikTok Creative Center, Gemini free tier)
kit/fonts/             OFL fonts: Inter, Inter Tight, JetBrains Mono, Noto Sans Devanagari, Tiro Devanagari Hindi, Cormorant
templates/explainer/   voice-timed explainer skeleton (learnAIwidAragorn)
templates/mood/        spec-driven music reel: looks cosmic | sunset | calm | light | image; beat pulses; word reveals
examples/transformer-explained/   the full 1:49 transformer reel (film.js, lines, timing): copy its scene patterns
```

Known environment notes (cloud sessions): `rm` can be blocked; the library's ffmpeg-7 loudnorm step is skipped (mix.py
normalises itself); speech-to-text checks can't download their model, so listen-check VO once; Instagram/YouTube pages
can't be fetched, so niche research goes through vidIQ.
