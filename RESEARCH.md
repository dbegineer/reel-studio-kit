# Research sources: paid and free

Reel-studio and niche-analyzer need three jobs done. Use the first source that is connected; fall back down the list.

| Job | vidIQ (connected, credits) | Free / near-free alternatives |
|---|---|---|
| **Find outliers** (top reels in a niche, views ÷ creator median) | `vidiq_instagram_tiktok_outlier_search` (5 cr) | **Apify** free plan ($5 credit/month, no card): Instagram reel scrapers by hashtag/profile at ~$1-3 per 1,000 reels; compute the outlier score yourself (views ÷ that creator's median of their last 12-30 reels). **YouTube Data API v3** (free key, 10,000 units/day; a search costs ~100 units, so ~100 searches/day) for Shorts. **TikTok Creative Center** (free, web; trending hashtags/songs/creators/videos by region + industry; full data with a free TikTok Business login). **OutlierFeed** browser extension (sort any public profile's reels by views; manual). |
| **Watch / analyze a reel** | `vidiq_watch_shortform_content` (10 cr) | **kit/analyze_video.py** (free, local: pacing, cuts, palette, light, audio type, tempo, loudness, hook + sheet images for the model to read). **Gemini API free tier** video understanding (own free key; public YouTube URLs or uploaded files) when a transcript/spoken content matters. Apify reel-transcript actors (~$0.015/reel). |
| **Profile stats** (a creator's reels + plays) | `vidiq_ig_profile`, `vidiq_ig_profile_reels` (5 cr) | Apify Instagram profile/reel scrapers (free credit); Social Blade (free, basic stats). |

Notes
- Instagram/YouTube/TikTok pages can't be fetched from the cloud workspace; scraping goes through Apify or the user's browser.
- Apify is reachable through the desktop app connector on Aragon's computer (mcp__remote-devices__Apify__*) when that app is online.
- Respect platform terms: use public data for pattern research only; never re-upload others' videos as footage.
