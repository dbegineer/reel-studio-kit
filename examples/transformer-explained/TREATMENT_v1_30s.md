# Inside a Transformer: treatment

**Style:** Dark Tech Keynote (dark-keynote). Accent: electric violet `#8B7CFF` (channel brand purple).
**Format:** 1080×1920 vertical, 24 fps, ~26 s film + 5 s channel CTA card = ~31 s. Text-only (no narration), on-screen caption toasts + tuned score.
**Audience:** Instagram learners on learnAIwidAragorn. One idea per screen, readable on a phone.

## Facts (checked)
- Tokens: smallest units of a language model: words, subwords, characters or bytes (Anthropic glossary).
- LLMs are pretrained to predict the next word given previous context (Anthropic glossary).
- Each token → embedding vector (list of numbers); stacked transformer blocks; each block = self-attention + feed-forward; causal attention looks only at earlier tokens; final head gives next-token probabilities (Jurafsky & Martin SLP3 ch. 8; Transformer Explainer, arXiv 2408.04619).
- Attention resolves meaning from neighbours ("river" vs "deposit" for *bank*).

## Three candidate structures
1. **Journey of one sentence** (zoom ladder): a typed prompt is split, numbered, attended to, stacked, and finished by one new word. Each step = one UI moment, labelled 1–5.
2. **Number first**: open on a giant "0.41", reveal backwards that it is the chance of the next word, then explain how the model got there.
3. **Side by side**: the same word "bank" in two sentences (river / money) running in split screen, attention pulling each to a different meaning.

**Choice: 1.** It matches a carousel-style lesson (steps in order), and 30 s is enough for five beats only if each is one clean motion. Structure 3's contrast survives inside beat 3 (riverbank, not money).

## Beats (24 fps, 96 BPM, beat = 0.625 s)
| t | Beat | Picture | Caption toast |
|---|---|---|---|
| 0–3.1 | Hook | Locked close on a prompt window; the cursor (protagonist, violet) types "We sat by the river bank". Headline: "What does AI do with this?" | — (typed text is its own subtitle) |
| 3.1–7.2 | 1 · Tokens | Prompt window collapses into the sentence; it splits into 6 token chips that snap to a row on the beat | "Step 1: your text is split into tokens" |
| 7.2–11.2 | 2 · Embeddings | Each chip drops a column of number bars (additive build, one per beat) | "Step 2: each token becomes a list of numbers" |
| 11.2–17.6 | 3 · Attention | "bank" lights violet; curved lines reach back to every earlier chip, thickness = weight; "river" thickest. Small tag: *bank = riverside, not money* | "Step 3: attention. Each word looks back at the words before it" → "'river' tells the model which 'bank' this is" |
| 17.6–21.2 | 4 · Layers | Pull-back: the row becomes one slab; slabs stack (×N) in a top-down/2.5D view | "Step 4: this repeats through many stacked layers" |
| 21.2–26.2 | 5 · Next token | A probability card: watching / and / . with bars; top bar violet, word flies to the end of the sentence | "Step 5: it predicts the next token, one at a time" (card labelled "example") |
| 26.2–31.2 | CTA | Channel end card (same as previous reel), violet accent | — |

Logo: channel avatar (circle) small, top-right, whole film.

## Sound
Additive build on felt marimba-like tones (synthesised), one note per beat added per step, all centred, one mode (D major pentatonic); felt ticks for keystrokes, glass taps for chip snaps, low sine pulse under layers; final chord lands on the word fly-in. Silence for a breath before the CTA.
