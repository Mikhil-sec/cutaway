# Progress

> **Current work (2026-12-08): read [HANDOFF_CHROMA.md](HANDOFF_CHROMA.md) first.** It covers the Chroma Awards entries: the Behind the Door music video in production and the Cars24 ad.

Last updated: 2026-12-08.

## Status (2026-12-09, later): Behind the Door v1 complete

- All 34 shots are animated, with ghost falls, styled lyrics to the end, and the ElevenLabs SFX and the friend's line mixed in.
- Film: `films/behind_the_door/lyrics/out/behind_the_door_v1.mp4`.
- Magnific: 22,650 of 40k spent. ElevenLabs: 9,888 of 40k.
- Next: the user's notes, then the Cars24 ad (fal).

## Status (2026-12-09): Behind the Door, shots 01–19 animated with styled lyrics to 1:27

- Verse 2 (13–19) is done; Magnific spend 14,590 of 40k. Details at the end of `films/behind_the_door/SHOTLIST.md`.
- Next: the user's notes on `cuts/verse2_v1_phone.mp4` and `lyrics/out/act1_lyrics_v1_phone.mp4`, then chorus 2 (20–24).

## Status (2026-12-08, late): Behind the Door, shots 01–12 animated

- Shots 08–12 have keyframes (14 images, 910 credits) and Kling 3.0 clips (2,310 credits). Magnific spend: 10,390 of 40k.
- Rough cut `films/behind_the_door/cuts/chorus1_v1_phone.mp4` is waiting for the user's notes.
- Next: the user's notes, lyrics for 0:30–0:58 in Remotion, then shots 13–19 (verse 2).
- Details are in `docs/HANDOFF_CHROMA.md` and at the end of `films/behind_the_door/SHOTLIST.md`.

## Status (2026-12-08): change of plan

- **The dodo film:** the user and a teammate re-polish it with local generation on the teammate's GPU laptop. No Kling re-render, and no Magnific or fal spend. `films/dodo/UPGRADE_PLAN.md` still holds the shot notes.
- **Focus:** the **Cars24 ad** (`films/cars24/CONCEPTS.md`, direction v3, "30-Day Vlog") and a **music video**, both made with Kling for the Kling Awards.
- **Budget:**
  - Magnific (cap 38k, 0 spent): Cars24 about 22–26k, music video about 12–16k.
  - fal ($25.28 usable): the song, voices, and extra music-video clips.

## Status (2026-11-28): Chroma Awards S2 entries (branch `chroma-prep`)

- **The Dodo Came Back won 3rd prize at MFDC** (AI category). MFDC has no objection to publishing it in full.
- **Targets:** all close 2027-01-07 unless noted.
  1. The dodo film, upgraded, in Chroma Film & TV "Animation & Anime". Plan: [films/dodo/UPGRADE_PLAN.md](../films/dodo/UPGRADE_PLAN.md).
  2. A Cars24 spec ad in Chroma Ad "Automotive". Brief summary and concepts: [films/cars24/CONCEPTS.md](../films/cars24/CONCEPTS.md). The brand kit is in `films/cars24/brand/` (gitignored).
  3. Maybe a XyberDreams Reel (Hero Product Awards, 5–60 s on Instagram, closes 5 Jan).
  4. The RPG game entry runs separately in `C:\Dev\Project_RPG`.
- **Student fellowships:** see the local handoff notes (`docs/HANDOFF_CHROMA.md`, not in git).
- **Money:**
  - **fal `bootcamp` profile: the $27.28 left is now the user's own** (confirmed 2026-11-28).
  - **Magnific:** about 40k credits we may use (details in the local handoff notes). `cutaway/magnific.py` is a new API client with a credit ledger (`ledger_magnific.json`) and a hard cap of 38k. It needs `MAGNIFIC_API_KEY` in `.env`. The API's credit costs are unconfirmed, so make one test call, read the real balance before and after, then `calibrate()`.
  - **Meta models:** keyframes and reviews, as before.
  - **OpenArt:** 500 trial credits, non-commercial, so don't use them for entries.
  - **ElevenLabs:** we have only used it through fal. The Starter plan is $1 for the first month until 1 Dec. It is optional, but it gives cleaner proof for the ElevenCreative tool award.
- **Next:**
  1. The user picks a Cars24 concept and approves the dodo shot list.
  2. Get a Magnific API key, then one test call (with the user's OK).
  3. Repaint keyframes for the user to approve.

## Status (2026-11-24): both films done; the next session starts a new film

- **The Dodo Came Back** is finished and was submitted to MFDC on 16 Nov (details further down, from 2 Nov).
- **55 Spring Festivals** is finished and was submitted at the bootcamp on 21 Nov.
  - The submitted file is `films/bootcamp/backup_v1/55_Spring_Festivals_RNA_team.mp4` (3:58.8, 1280x720). In it, FLUX spoke the on-camera dialogue and ElevenLabs did the off-screen lines.
  - A later version, `films/bootcamp/55_Spring_Festivals_final_v2.mp4`, re-voices every line with ElevenLabs v3. It was not submitted.
  - The plan, rules and decisions are in [BOOTCAMP.md](BOOTCAMP.md) and [BOOTCAMP_FILM.md](BOOTCAMP_FILM.md); the final shot plan is `films/bootcamp/film.json` (31 shots).
  - Public copy: `films/55_spring_festivals/` (README, compressed film, keyframes, character sheets, plan, AI Creation Statement).
- **GitHub:** everything is merged into `main` (PRs 1 to 7). The README leads with the image-to-video crew and shows both films with GIFs. Teammates Seeya Awotar (seeya0611) and Yorvan Rengasamy (yorvan2401) are invited as collaborators and credited.
- **fal accounts:**
  - `bootcamp` profile (`ledger_fal_bootcamp.json`, cap $58): $32.72 spent; **$27.28 left; since 2026-11-28 it is the user's own.**
  - `dodo` profile: the user's own account, $44.21 of the $45 cap spent.
  - FLUX 3 Max's half-price offer ended on 23 Nov. **720p now costs $0.17/s**, so a 4-minute film is about $41 per full take.
- **Meta Model API:** about $11.50 used on the bootcamp day (about $20 in total). Whether the hackathon credit still pays is unconfirmed; the dashboard updates late.

## Starting a new film (bootcamp pipeline)

1. **Agree the basics with the user first:** the story (the user supplies the core idea), the style, the length, the deadline and the rules, and **the budget and whose fal account pays**. Add a new profile to `PROFILES` in `cutaway/i2v.py` with its own ledger and cap, and select it with `CUTAWAY_FAL_PROFILE`.
2. **Make the film folder configurable.** `FILM` in `cutaway/bootcamp.py` is hard-coded to `films/bootcamp`. Change it to take a `--film` argument or an environment variable before starting; otherwise the new film overwrites the bootcamp working folder. `meta.CONTEXT["film"]` and `statement()` also say "bootcamp".
3. **Move the film-specific text out of the code.** `cutaway/bootcamp_final.py` has *55 Spring Festivals*' subtitles (`LINES`), captions (`CAPTIONS`), photo inserts (`PHOTO_AFTER`), title, end card and credits hard-coded. Move them into the film's `film.json`.
4. **Write `film.json`** (format in the `bootcamp.py` docstring; `films/bootcamp/film.json` is a full example). Keep:
   - `look` (Muse Image style line), `sheet_look` (plain model-sheet style) and `motion_style` (the FLUX prefix: "Continue the uploaded image... maintain faces... no morphing... alive from the first frame").
   - Character sheets per age, where older ages use `refs: ["@younger"]`.
   - Frames whose refs point at the shot they must cut with (`@sid.frame`).
   - Short shots (5–8 s) with one camera move each, end frames only where the landing matters and the start and end frames are close.
   - English dialogue as TTS `voice` lines when lips aren't the focus, because FLUX garbles names.
5. **Run:** `sheets` → send previews → `keyframes` (3 candidates each) → send the final keyframes for approval → one paid test clip → `video --yes` (set `CUTAWAY_FAL_BUDGET_USD` to keep money back for audio) → `review` → labelled rough cut → the user's notes → retakes (set `choice` in a shot's `state.json` to the take you want) → `voice --yes` → `score --yes` → `bootcamp_final timeline` and `render`.

## Known issues (fix before the next paid run)

- **`i2v._run` leaks a reservation when the submit itself fails** (e.g. wifi drops: `ConnectError` after `_reserve`). The ledger then over-counts. It's safe, but it blocks budget. On 21 Nov it was reset by hand to fal's real bill. Release the reservation in an `except` around the `httpx.post`.
- `best_take()` prefers reviewed takes, so an unreviewed retake loses to an older reviewed one. Either review new takes or set `choice`.
- `bootcamp_final.render` writes `55_Spring_Festivals_final_v2.mp4` (hard-coded name).
- A global "everyone is moving" line in `motion_style` contradicts quiet scenes (bedside, empty room). Let a shot override or skip it.

## Earlier: the dodo film (as of 2026-11-02)


## Status (2026-11-02, end of day)

- **The film is locked: v7** (2:04, with sound; Muse Wonder 7/10). The user showed it to friends, who liked it and found the ending moving. File: `films/dodo/film_1920.mp4`, also in `films/dodo/versions/v7/`.
- **Code and docs are pushed** (commit 9b4fcc0 "Sound design and score..." plus the follow-up for the disclosure and demo).
- **AI disclosure regenerated** for the video pipeline (`films/dodo/AI_DISCLOSURE.md`, `generation_records.jsonl`). `disclosure()` now builds it from the timeline in film order: the extent of AI use, authorship (with the author's direction notes), the models with costs (fal billed $44.21), the sound design, and for each shot the keyframe prompt, motion plan, takes with Muse Spark scores, the take chosen, trims and sound. `CREDITS.md` lists all the fal models as commercial-licensed (checked 2026-11-02) and Real-ESRGAN.
- **Hackathon demo built with sound:** `films/dodo/makingof/making_of_i2v.mp4` (2:53, -16 LUFS), with a phone copy at `demo_share.mp4`, sent to the user.
  - New panels: sound design, with a dodo call heard over it; Muse Wonder "watches and hears"; seven cuts v1–v7.
  - `makingof.soundtrack()` plays the film's own sound under film excerpts and continues the score under the panels.
  - The excerpt is the last ~40 s, from s15.
- **Docs:** `docs/SUBMISSION.md` was rewritten (124 s, 18 of 21 shots ≥7, sound, Who it's for, $44.21). `docs/X_POST.md` has a long version and a version under 280 characters.
- **Spend:** fal $44.21 of the $45 cap, with about $2.79 on the card. No more fal spending without the user's go-ahead. The Meta API has used about $8.3 of $150.
- s12b take 2's Muse Spark review (8/10) was restored into its state from `generation_log.jsonl`; it had been logged but not saved.

### Hackathon rules (from third-party write-ups of the official waiver; the user should check the Cerebral Valley page)
- Submit on the Cerebral Valley portal (`cerebralvalley.ai/e/meta-ai-developer-hackathon/hackathon/submit`) by **Nov 4, 9:00 PM ET (EST, 02:00 UTC Nov 5)**. Required: the project, with a working demo and a demo video. Our notes say the video is 3 minutes at most.
- Judging: Impact 30%, Use of Meta AI tooling 25%, Demo (including video quality) 25%, Technical depth 20%. Indie lens: creativity, technical ambition, does it work.
- Bonus prizes may include community vote and most viral. The X post helps there.

## 2026-11-01: image-to-video bake-off done

- The user agreed to image-to-video and set up fal.ai. `FAL_KEY` is in `.env`; it uses the `API` preset, so it can't read the balance.
- **Budget: $45 of the user's own money; $50 only if really needed.**
  - `HARD_CAP_USD` in `cutaway/i2v.py` is set to 45.
  - The ledger is `ledger_fal.json` (gitignored).
  - Each stage script has its own cap on top of that.
- `cutaway/i2v.py`: fal queue client.
  - Submits the keyframe as a JPEG data URL, polls, downloads, and logs to `generation_log.jsonl`.
  - Reserves `margin` × list price upfront, then settles to list price.
- Bake-off: `experiments/i2v_bakeoff.py`.
  - Shots s03, s12 and s19, 5 s each, through MiniMax H3 (A), Kling 2.6 Pro (B) and Wan 3.0 (C). Cost **$2.55**.
  - Outputs and blind A/B/C comparisons are in `films/dodo/i2v/bakeoff/` (gitignored). Sent to the user; **waiting for their pick**.
  - My notes (not shared yet, to keep the test blind):
    - All three kept the style.
    - H3 adds its own sun flare. Its free audio looks like it includes music; the prompt can ask for "ambient only".
    - Kling outputs 1920×1080 and added a bus passing close in the foreground.
    - Wan 3.0 pulled out far and invented city that isn't Port Louis.
- Outputs: H3 is 1344×768 at the 768P setting (2K is an upscale); Wan 3.0 is 1280×720.
- Live prices come from the fal API `/v1/models/pricing`. Kling 4.0 is $0.157/s and Seedance is token-priced, about $0.15–0.25/s; both are too expensive for 2–3 takes per shot.
- **User direction: the film must flow like a movie,** with good transitions where needed, and redraw scenes with Muse Image if needed.
  - Plan: use start and end frames (all three models accept `end_image_url`) so shots connect.
  - Muse Image paints end frames and redraws scenes (billed to the Meta credit).
  - Muse Spark writes the motion prompts.
- **User picked C, Wan 3.0, for every shot.**
- **Real fal billing** (read with a BILLING-preset key, stored as `FAL_READONLY_KEY`):
  - Wan 3.0 costs $0.10/s at 720p and $0.20/s at 1080p. The list shows $0.05/s, which is presumably the 480p rate.
  - H3 billed 6 s for a 5 s clip. Kling costs exactly $0.07/s.
- **Spent $4.45 of the $10 loaded**, including one 1080p test clip of s12.
- `i2v.py` now reconciles the ledger with fal's usage records before and after every clip; the higher figure wins.
- MFDC sets no resolution rule (see `docs/MFDC_RULES.md`), but technical quality is judged.
- **Plan:**
  - Generate at 720p, about 2 takes per shot, roughly $28.
  - Upscale locally with Real-ESRGAN's anime video model (free); test it against the native 1080p s12 clip first.
  - Keep a buffer of about $12.55.
- The user topped up $25 and allowed running Real-ESRGAN (`tools/realesrgan/`, gitignored). Real-ESRGAN won the upscale comparison; it takes about 2.8 s per frame on the Intel Arc.
- **Production stage built:** `cutaway/animate.py`.
  - Director stages: `motion`, `i2v` and `upscale`, plus `cut --source i2v`.
  - `motion.json`: Muse Spark planned every shot's motion and transition in one call, seeing all the keyframes. It used a dream-match from sleep to waking, and mirrored the opening at the end.
  - Takes go to `shots/<id>/take_N.mp4`, and Muse Spark reviews each one against its keyframe.
  - The chosen take goes to `shot_i2v_1280.mp4`, trimmed to 24 fps.
  - Spending rules: `PRODUCTION_CEILING_USD = 30.50` on the absolute fal ledger; first takes for every shot before any retake; retakes worst-first, never touching funds owed for first takes; at most 3 takes per shot.
- **Pilot, s01–s04: $4.10 for 7 takes.** s01 9→8/10 and s02 9/10 passed first time. s03 failed at 4/10 (the street morphed into another avenue), then passed at 7/10. s04 scored 6, 6, then 8/10; the bus kept showing legible text.
  - Pilot cut: `films/dodo/i2v/pilot_s01-s04.mp4`, sent to the user.
  - fal ledger = real = $8.55; balance $26.45.
- **The user approved all three:**
  - The forest opening moves from dawn to evening.
  - s02 repainted as the same rock and light, from closer (`match_shots` in the keyframe); s01 ends mid-crouch, then a cut on action.
  - Text cards: see `films/dodo/story.md` "Text cards"; they're read from `films/dodo/captions.json` and burned in by `cut`. The third line, "It was not the only one.", is a proposal still to be confirmed.
- New s01 and s02 passed first time (8 and 9/10), and the cut connects.
- **The production limit was raised to $34.50** at the user's request: use all $35 loaded and stop cleanly. The user tops up tomorrow if needed.
- **The laptop hibernated mid-run** (battery). s08's clip had been paid for but not collected; it was recovered from fal by request id.
  - `i2v.generate` now writes `take_N.pending.json` before waiting, counts only answered polls toward the timeout, and resumes leftover requests on the next run.
- **Most city first takes failed** because Wan exaggerates camera moves (s05, s06, s07, s09). I stopped the run between clips, and Muse Spark rewrote s10–s21 for near-locked cameras (`animate.revise_motion`), then the run resumed (log in `films/dodo/i2v_full2.log`).
  - Real spend was $13.25 at the restart.
- **Production finished on 2026-11-02. fal real spend is $32.00 of the $35 loaded; $3.00 is left.**
  - 19 of 21 shots are accepted at 7–9/10. s11 keeps its 6/10 take. s05 keeps take 3 (4/10): the keyframe puts the dodo in the corner, so every model walks it into the road. On screen it reads as wandering, and it's flagged for the user.
  - The user suggested trying another model on failing shots, so a fallback was added: `WAN_TAKES = 2`, then `FALLBACK = kling26` for 2 takes. Kling rescued s06 (8/10). It stays faithful but under-acts.
  - An s10 request sent just before a process was killed was paid for and recovered (`orphan_take.mp4`). Never kill a run: create `films/dodo/i2v.stop` instead. For an old process, place a ledger hold so its budget check stops it.
- **Rough cut v2:** `films/dodo/i2v/roughcut_v2.mp4`, 139.2 s, 720p, with text cards; sent to the user.
- **Upscale done** (Real-ESRGAN, free): `shot_i2v_1920.mp4` for all 21 shots; s06 is native 1080p from Kling.
- **Final cut v1:** `films/dodo/cut_1920.mp4`, 1920×1080, 24 fps, 139.2 s, with text cards, no sound. A phone copy (`i2v/final_1080p_v1_share.mp4`, CRF 28, under SendUserFile's 30 MiB limit) was sent to the user.
- **Muse Wonder critique of the video cut: 6/10** (`critique_i2v.json`, new `critique --source i2v`: notes only, nothing applied; it sends a 960-wide proxy).
  - Strengths: the sleep bookend, the recognisable journey through Port Louis, s08's irony, the s15 reveal, the s19 peak.
  - Weaknesses: static holds (s07, s17, s18, s20); no capture between s12 and s13; the umbrellas change in s12 and the mural in s17; our dodo not distinguishable at s15/s16; flicker in crowds; s21 shows a real forest, which contradicts the end card.
  - Free fixes it names: trim s05, s07 and s20. The rest are retakes or repaints (fal money, user's call).
- **Hackathon demo draft v1:** `films/dodo/makingof/making_of_i2v.mp4` (2:42, no sound), built by `experiments/build_makingof.py` with `makingof.build_i2v` (`--blender` builds the old one). It shows: cold open, problem, motion plan, photo vs keyframe, keyframe check, take comparisons (s09, s03), Wan vs Kling (s06), the s01-s02 flow fix, spend, the Muse Wonder critique, and the film from s15 to the end card (about 52 s). Sent to the user.
- `docs/SUBMISSION.md` and `docs/X_POST.md` are rewritten for the video pipeline.
- **2026-11-02, after the user's answers:**
  - s21 repainted in the enclosure (the real forest was a mistake), with `match_shots: [s19_press_mural]`; Wan take 1 scored 8/10 ($0.80). fal real spend is now $32.80; the card holds $2.20.
  - Free trims in `motion.json` (`trim: [in_s, out_s]`, applied by `cut`): s05 0–2.75 s, s07 3.0–8.4 s, s20 0–3.0 s. The film is now 129.4 s.
  - The demo shows the last ~40 s of the film (`build_i2v(excerpt_s=40)`: from s17 to the end card). The user approved about 40 s.
  - Committed and pushed as 9e14094 (with the user's go-ahead). `films/*/makingof/` is gitignored, so no film footage is in the repo.
  - Film v2 and demo v2 were sent to the user.
  - Sound plan, proposed and not yet approved: Muse Spark writes the music brief and ElevenLabs Music composes it (about $1.40). MMAudio adds synced sound effects (about $0.15). A few sad dodo calls from ElevenLabs sound effects, modelled on the Nicobar pigeon (its closest living relative). The audio models must go through the fal ledger cap first. The user's own voice is suggested for the demo voice-over.
- **Next:**
  1. The user's verdict on s05, s11, the third text card, the demo draft, how much film the public demo may show (MFDC prior publication), and a voice-over or not.
  2. `sound --final`: ambience now; music waits for the user's licensed track in `films/dodo/music/`.
  3. Muse Wonder critique. Do NOT run the `critique` stage as is: `apply_critique` writes 2.5D-era changes (actions, intensity) into the plan. Write an i2v-aware critique first.
  4. Disclosure: add Wan/Kling and fal, and the text cards.
  5. Making-of and hackathon demo; the hackathon is due Nov 4, 9 PM ET.
- **Next:** upscale test; build `director` stage `i2v`, with Muse Spark writing motion prompts and reviewing takes, plus end-frame continuity; show the first few shots before the full run.

## 2026-11-02 (later): rounds 2-4, sound, versions

- **Budget:** the user topped up $12 (card total $47 loaded) but the cap stays **$45**. fal real spend is **$44.21**; nothing more is to be spent without the user's go-ahead. `PRODUCTION_CEILING_USD` is 44.00. One s12b retake was run with an explicit `limit=44.95`, inside the $45 cap.
- **Versions** live in `films/dodo/versions/` (gitignored): v1 (rough, 6/10), v2 (trims, s21 fixed), v3 (sound, 6/10, `critique_i2v.json` inside). Keep every version; a round can make things worse.
- **The user's friend approved use of their Caudan photos** (`refs/port_louis/WhatsApp ...`). They are used for s12, s12b (umbrella street) and s07 (canal). `refs/` stays out of git. Credit them in the disclosure, without a name unless the user gives one.
- **Picture changes:**
  - s03: the dodo wakes on its own forest rock, now in a roadside garden bed (the city grew around it).
  - s04: the startle happens on that rock.
  - s05: a frightened escape through a Chinatown back street, toward the gate.
  - s12: the umbrellas hang overhead.
  - **s12b_crate_closed (new):** a keeper's hands close the crate lid. The take was chosen by hand: take 2, tied 8/10.
  - s15: five varied dodos.
  - s17 and s18: the mural matches s19.
  - s07: the real Caudan canal with Le Pouce.
  - Trims are in `motion.json`: s09, s16 and s20, with a dissolve into s20.
- **Muse Image's filter** refused the capture six times, inconsistently. The same prompt passed with the s11 keyframe as a reference.
- **Sound (`cutaway/score.py`, stage `score`):**
  - Muse Spark designs it (`sound_design.json`).
  - ElevenLabs Music composes it from a composition plan whose section durations come from the timeline: `music/score_v1.mp3`, $1.80 (billed per whole minute).
  - MMAudio makes each shot's synced effects (`shots/*/sfx.wav`).
  - ElevenLabs sound effects make 5 dodo calls, modelled on the Nicobar pigeon (`sound/calls/`). call_05 was regenerated because the sigh read as human.
  - The mix is loudness-normalised to -16 LUFS.
  - `score.conform()` re-edits the score to a new timeline, so trims don't need a new score.
- **The critique now hears the sound:** it reports `can_hear_audio`, and it said true with accurate notes.

### Versions and critiques (all in `films/dodo/versions/`)

| Version | Length | Muse Wonder | What changed |
|---|---|---|---|
| v1 | 2:19 | 6/10 | First full video cut, silent |
| v2 | 2:09 | – | s21 in the enclosure; trims |
| v3 | 2:16 | 6/10 | Sound; capture shot; s03 on its rock; s05 Chinatown escape; s12, s15, s17 repainted |
| v4 | 2:11 | 7/10 | s04 on the rock; s07 real Caudan canal; s18 mural; keeper's hands; softer last call |
| v5 | 2:10 | 7/10 | s16 moved before s15; s20 cut |
| v6 | 2:07 | 7/10 ("competition-ready") | s15 back before s16; s17 shortened |
| **v7** | **2:04** | **7/10** | s13 and s16 trimmed. **Current film.** |

- The score levelled off at 7, and the critic flips on some notes (the s15/s16 order), so the loop was stopped at v7. `pacing` was removed from the critique schema because it kept coming back degenerate; a malformed reply is retried.
- **Remaining notes, all needing paid retakes after a top-up:**
  - s05 should scurry more.
  - s04's neck stretches too far.
  - s12's umbrellas are too saturated against s10/s11.
  - s14: the crate is too small, and the keeper smears.
  - s15: our dodo can't be told apart from the other five.
  - s19 should press clearly against the painted forest.
  - s02 should fall into blue dusk.
  - s09: the dodo looks giant.
- **Free notes not yet acted on:** trim s07 to about 3 s; cut s16 entirely (the critic contradicts itself on this).
- **Next (hackathon, by Nov 4, 9 PM ET):**
  1. The user watches the demo draft and says what to change.
  2. Optionally, a voice-over in the user's own voice: record it over `making_of_i2v_silent.mp4`, or re-time the panels to it.
  3. Upload the demo (YouTube unlisted or similar), add the link to `docs/SUBMISSION.md`, and submit on the Cerebral Valley portal.
  4. Post on X with the demo attached, then add the post link if the portal asks for it.
- **MFDC (by Nov 13, 4 PM Mauritius):** submit `film_1920.mp4` plus `AI_DISCLOSURE.md`. Check the official submission page for the file format and the T&Cs on prior publication; the public demo shows only the last 40 s.

## Decision in progress: switch to image-to-video (background)

The plan is to keep everything up to and including the keyframes, then animate each keyframe with an image-to-video (I2V) model instead of the Blender 2.5D render. Cutaway gains a "video model" renderer beside the Blender one, and the harness:
- writes the motion prompts with Muse Spark;
- generates 2–3 takes per shot;
- has Muse Spark (video input) reject broken takes: morphing, extra legs, an off-model dodo;
- has Muse Wonder critique the cut.

Disclosure and records carry over.

Advice given to the user:
- **Skip the Grok Imagine subscription** ($18/month). Its limits are unpublished, clips max out at about 15 s at 720p, and there's no API on that plan, so it would mean uploading every take by hand. The Grok API costs about $0.14/s.
- **Use fal.ai pay-per-use instead.** Rough prices as of 2026-10:

  | Model | Price | Note |
  |---|---|---|
  | Kling 2.6 Pro | ~$0.07/s | Top candidate |
  | Hailuo 2.3 Standard | ~$0.28 per 6 s clip | Cheapest |
  | Veo 3.1 Lite / Fast | ~$0.05–0.10/s | |
  | Wan 2.5 at 720p | ~$0.10/s | |

  Check the current prices on fal.ai before building.
- **Budget: up to $40 of the user's own money.**
  - Bake-off: about $4. Shots s03 (waking in the city), s12 (ring of tourists) and s19 (mural), run through Kling, Hailuo and Veo Lite. The user picks the winner by eye.
  - Production: about $20–30. Roughly 140 s × 3 takes.
  - Buffer: about $5.
- **Waiting on the user:**
  1. Agree to the plan.
  2. Create a fal.ai account with a spend limit.
  3. Put `FAL_KEY=...` in `.env`. They shouldn't paste it in chat.

**Next steps once `FAL_KEY` exists:**
1. Look up fal's current API docs (Context7 or web) for the queue/subscribe API and the exact model endpoint ids. Then write `cutaway/i2v.py`:
   - upload the keyframe;
   - submit the prompt with duration and aspect;
   - poll and download;
   - add a cost cap and ledger like `meta.py`, and log to `generation_log.jsonl`.
2. Run the bake-off script in `experiments/` and send the clips to the user with SendUserFile.
3. Add an `i2v` render path to `director.py`. Have Muse Spark write the motion prompt from shot intent, action and camera. Add take selection, then cut, sound, critique and disclosure (add the model and provider to AI_DISCLOSURE).
4. Re-make the full film and rebuild the making-of. The hackathon story becomes "harness picks and checks video-model takes; Blender 2.5D as the cheap fallback".

## Open items waiting on the user

- Feedback on the demo draft, and a decision on the voice-over.
- Review the AI disclosure, especially "Human and AI authorship" and the director decisions made on their behalf.
- Fill in the Cerebral Valley form (it needs the user's login) and post on X.
- The MFDC entry form and the T&Cs on prior publication.

## Key facts for a fresh session

- Meta API base `https://api.meta.ai/v1`. Muse Image (`/images/generations`, `/images/edits` with up to 10 refs, ~$0.01 each) and SAM 3.1 go through `/responses`. Chat models are `muse-spark-1.3` and `muse-wonder-1.0` (both take video input) and `muse-voice-transcribe-1.0`.
- Per-shot state: `films/dodo/shots/<id>/state.json`, plus keyframe, plate, layers, spec, and frames/clips. Keyframes can be locked. Repaints need a second-opinion gate, and nothing is deleted (old keyframes are archived as `keyframe_prev{n}.png`).
- Lessons learned are in `docs/LESSONS.md`. Licences and credits are in `CREDITS.md`.
- Untracked film artifacts (critiques, plan.json, disclosure, timeline) sit in `films/dodo/`. Decide whether to commit them before submission.
