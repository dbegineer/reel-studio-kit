# CCA-F Game Series: 10 episodes for @learnwitharagorn

Style: white pixel world, violet + orange, the AI bot hero, chiptune music, English VO (am_michael), 35-45 s each.
Every fact below was checked against Anthropic's live docs on 14 Dec 2026 (sources at the end of each episode).
Pattern: hook (opens the big question) → beats (each answers one question and opens the next) → payoff → CTA "Follow us" + "Next level" teaser.

---

## EP1 · L0-1 Which Claude model? · Game: CHARACTER SELECT (VS fight)
**Hook (0-3 s):** "Picking the biggest AI model is a rookie mistake."
**VO:**
1. Choose your fighter. Four Claude models, four different jobs.
2. Haiku 5.5: the fastest. Built for high-volume work like classification and routing.
3. Sonnet 5.5: the best mix of speed and smarts.
4. Opus 5.5: long-running agentic coding. Anthropic says: not sure? Start here.
5. Fable 5.2: the most capable, for the hardest reasoning. Also the most expensive: 8 dollars per million input tokens.
6. So which one checks 100,000 test results every night? Haiku. High volume, simple task.
7. Pro tip: before switching models, try tuning the effort setting.
**On screen:** 4 fighter cards with SPEED / SMARTS / COST bars; prices $0.10, $2, $4, $8 per M input.
**CTA:** "Follow us. Next level: your first API call."
Sources: platform.claude.com models overview; choosing-a-model ("Tuning effort is often a better lever than switching models").

## EP2 · L0-2 Your first API call · Game: PLATFORMER
**Hook:** "Your first Claude API call needs just 3 things."
**VO:**
1. Level 1: collect the model. Which brain answers you? claude-opus-5-5.
2. Level 2: collect max_tokens. How long can the answer get?
3. Level 3: collect messages. What you're actually asking.
4. Hit send, and the response chest opens. But what's inside?
5. content: the answer. stop_reason: why Claude stopped. usage: input and output tokens. That's your bill.
**On screen:** 3 coins labelled model / max_tokens / messages; terminal shows the 6-line Python call; chest opens to content / stop_reason / usage.
**CTA:** "Follow us. Next level: why Claude forgets you."
Sources: Create a Message API reference; streaming example response (id, content, model, stop_reason, usage).

## EP3 · L1-1 Messages and roles · Game: OBSTACLE COURSE
**Hook:** "Claude forgets you after every single message."
**VO:**
1. So how does it remember your chat? It doesn't. Your app does.
2. The Messages API is stateless. Every request sends the full conversation again.
3. Each checkpoint, the bot carries a bigger backpack: user, assistant, user, assistant.
4. Turns alternate. Two user messages in a row get combined into one turn.
5. And the system prompt? It sits on top, outside the messages list.
6. Drop the backpack, and Claude starts from zero.
**On screen:** checkpoints 1-4, backpack grows with message bubbles; JSON messages array.
**CTA:** "Follow us. Next level: why your 10th message costs more."
Sources: "Using the Messages API" (stateless, send full history); Create a Message Batch reference (consecutive turns combined).

## EP4 · L1-2 Tokens and compounding cost · Game: FALLING BLOCKS
**Hook:** "Your 10th message costs way more than your first. Here's why."
**VO:**
1. Claude reads in tokens, small chunks of text. You pay per token in and out.
2. Message 1: a small block drops in.
3. But the API is stateless, so message 2 resends message 1 too. The stack grows.
4. By message 10, you're paying for the whole tower every turn.
5. Hit the top, and the context window is full.
6. The fix: keep history lean, and let prompt caching cut the cost of the parts that repeat.
**On screen:** token blocks stack per turn; input-token counter climbs; "CACHED" shield on the repeating bottom rows.
**CTA:** "Follow us. Next level: the 7 reasons Claude stops."
Sources: "Using the Messages API"; Agent SDK "How the agent loop works" (everything accumulates; repeated prefix is prompt cached, reducing cost and latency).

## EP5 · L1-3 All 7 stop reasons · Game: QUIZ SHOW (lightning round)
**Hook:** "Claude can stop for 7 different reasons. Most apps handle only one."
**VO:**
1. Lightning round. Why did Claude stop?
2. end_turn: it finished. Use the answer.
3. max_tokens: hit your limit. Raise it, or continue.
4. stop_sequence: it hit your stop word. Check which one.
5. tool_use: it wants a tool. Run it, send back the result.
6. pause_turn: a server-tool loop hit its limit. Send the content back to continue.
7. refusal: it declined. Read stop_details, retry on a fallback model.
8. model_context_window_exceeded: the context window filled up. Treat the answer as cut off.
9. Score: 7 out of 7? Your app is production-ready.
**On screen:** 7 quiz cards flip fast, timer bar, score counter.
**CTA:** "Follow us and comment your score. Next level: streaming."
Sources: "Stop reasons and fallback" quick reference (7 values); "Refusals and fallback".

## EP6 · L1-4 Streaming · Game: RACING
**Hook:** "Claude types word by word. It's not just for show."
**VO:**
1. Two karts, same answer. One waits for the full response. One streams.
2. Set stream to true, and the answer arrives as server-sent events.
3. message_start. Then content_block_delta, piece by piece. Then message_stop.
4. The streaming kart shows words instantly. Users stop staring at a spinner.
5. And you don't lose the full answer: the SDK's stream helper collects everything into the final message.
**On screen:** split-lane race; text appearing chunk by chunk in the lead kart's bubble; event names as track signs.
**CTA:** "Follow us. Next level: one line that turns Claude into an expert."
Sources: "Streaming messages" (stream: true, SSE event types, get_final_message helper).

## EP7 · L2-1 System prompts · Game: RPG CLASS SELECT
**Hook:** "One line turns Claude from generic into an expert."
**VO:**
1. Your bot starts as a generic adventurer. Level 1.
2. Equip a class with the system parameter: "You are a senior QA engineer."
3. Setting a role focuses Claude's behaviour and tone for your use case.
4. Keep the role in the system prompt, and put the task itself in the user message.
5. Same question, new class: sharper answers, right vocabulary.
**On screen:** class-select screen; stats jump after equipping the role; code snippet with system=.
**CTA:** "Follow us. Next level: why NEVER in your prompt isn't a guarantee."
Sources: "Prompting best practices" (Give Claude a role); "Giving Claude a role with a system prompt".

## EP8 · Deterministic vs probabilistic · Game: TOWER DEFENSE
**Hook:** "Writing NEVER in your prompt does not guarantee anything."
**VO:**
1. Enemy wave: a dangerous command heading for your repo.
2. Defence 1: a sign in CLAUDE.md that says "please don't". The model reads it and usually follows it. Usually.
3. Defence 2: a hook or a deny rule. The harness runs it every single time, whatever the model decides.
4. That's the difference: prompts are non-deterministic, hooks are deterministic.
5. Must happen with zero exceptions? Use a hook.
**On screen:** sign tower lets one bug slip through; hook wall blocks every bug; labels NON-DETERMINISTIC / DETERMINISTIC.
**CTA:** "Follow us. Next level: PreToolUse vs PostToolUse."
Sources: Claude Code "Best practices" (deterministic vs non-deterministic instructions); "Automate actions with hooks".

## EP9 · PreToolUse vs PostToolUse · Game: VS FIGHT
**Hook:** "Pick the wrong hook, and the damage is already done."
**VO:**
1. In this corner: PreToolUse. It fires before a tool call runs, and it can block it.
2. In that corner: PostToolUse. It fires after the tool call succeeds.
3. Round 1: stop rm -rf before it runs. Winner: PreToolUse.
4. Round 2: auto-format a file after Claude edits it. Winner: PostToolUse.
5. Rule: to prevent, go Pre. To react or clean up, go Post.
**On screen:** fighting HUD, round cards, the two example hooks as JSON.
**CTA:** "Follow us. Next level: the CCA-F's favourite trap."
Sources: Hooks reference (lifecycle table: PreToolUse "can block it", PostToolUse "after a tool call succeeds"); hooks guide examples (protected files, prettier).

## EP10 · Smarter architecture, not bigger · Game: MAZE CHASE
**Hook:** "On the CCA-F, the 'bigger model' answer is usually the trap."
**VO:**
1. Mission: review 50 files. First instinct: a bigger model and a bigger context. Wall.
2. Smarter route: one focused pass per file, then one pass to combine the results.
3. Need an honest review? Use a separate session with a fresh context, so the reviewer isn't grading its own work.
4. And before switching models, tune the effort setting.
5. Plan the route, don't just buy a bigger engine.
**On screen:** brute-force path hits walls; planned path collects "PER-FILE", "FRESH CONTEXT", "EFFORT" power-ups to the goal.
**CTA:** "Follow us. Level complete: you've cleared Season 1."
Sources: choosing-a-model (effort lever); Claude Code security-guidance (review runs as a separate Claude call with a fresh context). The per-file pattern is exam strategy from your diagnostic review, shown as a tip, not a doc quote.

---
Optional EP11 · The agent loop (Platformer): loop while stop_reason is tool_use, stop at end_turn, add a max-iteration guard. Source: "Handle tool calls" ("If the next response's stop_reason is also tool_use, repeat these steps").

---

# Extra videos you asked for

## T1 · How transformers work (remake) · Game: PLATFORMER, 5 levels
Same approved VO as the 1:49 reel (kept word for word), now as a game. Only the CTA line changes to "Come learn A.I. with us. Follow us for more."
- Title screen: "Your A.I. never reads words. It only sees numbers." / "Stay for step four, it's the clever bit."
- Level 1 Tokenization: the bot bumps a chip block, coins pop out as tokens ("We · sat · by · the · river · bank").
- Level 2 Query, Key, Value: three power-ups (Q = "what am I looking for?", K = "what I contain", V = "what I pass on").
- Level 3 Attention scores: "bank" shoots a beam at every word; score bars rise.
- Level 4 Softmax (boss level): raw scores become percentages; river = 62%. "bank" turns into riverside.
- Level 5 Next token: the last token picks the next word from the vocabulary; level clear.
- Level clear card: "+1 SKILL: TRANSFORMERS", "Follow us", "Next level: …".

## N1 · Breaking: GPT-6.3 Astra · Game: RACING (AI news)
**Hook:** "OpenAI's new model can work on one task for 24 hours straight."
**VO:**
1. Breaking: on December 11, OpenAI launched GPT-6.3 Astra, its new flagship model.
2. New engine parts: it can now see and hear: native audio and video understanding.
3. And a persistent mode that runs a single request for up to 24 hours.
4. The race: OpenAI's own chart shows it on top in 7 of 9 benchmarks. Claude Fable 5.2 leads the other two.
5. But on the independent Artificial Analysis Intelligence Index, it's second, one point behind Fable 5.2.
6. Price unchanged: 8 dollars in, 40 out, per million tokens.
7. So who's leading? Depends on your track. Test on your own work.
**On screen:** race HUD, karts ASTRA / FABLE 5.2 / GEMINI 4 NEON, a "24H" fuel tank, "OpenAI's numbers" vs "Independent" lap boards.
**CTA:** "Follow us for the AI race, every week."
Sources: OpenAI "Introducing GPT-6.3 Astra"; The New Stack (Dec 11); AI Weekly (24-hour persistent mode, 7 of 9 benchmarks); Crypto Briefing (Artificial Analysis: second, one point behind Fable 5.2); TestingCatalog and Digitbin ($8/$40 unchanged).
