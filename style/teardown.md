# shirusekaii: 3D explainer Shorts, style teardown

Channel: shirusekaii (YouTube, 71,900 followers). Analysed 22 Dec 2026 with the reverse-video skill.

| Short name here | Video | Posted | Length | Views | Likes |
|---|---|---|---|---|---|
| **Fox** | [YvYVW94Y8NI](https://www.youtube.com/shorts/YvYVW94Y8NI) | 17 Dec 2026 | 2:03 | 16,922,286 | 454,002 |
| **GPU** | [27R5Ndf1dkQ](https://www.youtube.com/shorts/27R5Ndf1dkQ) | 19 Nov 2026 | 2:08 | 4,744,306 | 191,121 |
| **Turbine** | [QCM2H3T4ooA](https://www.youtube.com/shorts/QCM2H3T4ooA) | 12 Nov 2026 | 2:07 | 3,500,040 | 90,822 |

All 1080x1920, 60 fps. Tags: (measured) from the scripts, (heard) from the audio models, (seen m:ss) from frames,
(inferred) is judgement. These three were given to us; we haven't compared them with the channel's weaker videos.

## The style in one paragraph

A two-minute, voice-only explainer set inside one persistent, ink-outlined cartoon 3D world. There is no presenter.
A virtual camera flies through the world almost without cutting, and whatever the narrator names happens on screen as
it is said. The script is a chain of problems: each fix causes the next problem. The narration is quick and plain
(about 210 wpm, 10-13 words a sentence). Text is minimal and in one heavy wide sans.

**What defines it**, ranked by how much each changes the feel:
1. **One world, one flying camera.** Fox and GPU have no hard cuts; Turbine has 7 in 127 s (seen, checked frame by frame).
2. **Problem, fix, new problem.** Every beat makes the next one necessary.
3. **Literal picture for every line.** Name a thing and it appears, breaks, glows or gets compared.
4. **Toon-shaded 3D**: black outlines, flat shadows, brushed texture, cutaways that show the inside.
5. **Nothing is ever still.** The picture changes in over 99% of quarter-second steps (measured).

## Hard numbers

| | Fox | GPU | Turbine |
|---|---|---|---|
| True hard cuts (seen) | 0 | 0, plus 2 white-out scene changes | 7 |
| Speech while talking | 210 wpm | 198 wpm | 219 wpm |
| Time spent talking | 89% | 97% | 90% |
| Words per sentence | 12.8 | 9.7 | 10.2 |
| Words in first 3 s | 11 | 10 | 15 |
| "You" per 100 words | 0.3 | 2.2 | 3.3 |
| Questions | 0 | 4 | 2 |
| Text system | every word, one at a time | short labels | short labels |
| Text on screen | 98% of frames | 89% | 57% |
| Brightness / saturation | 0.41 / 0.49 | 0.70 / 0.23 | 0.67 / 0.34 |
| Loudness | -18.3 LUFS | -17.0 | -17.0 |
| Background sound vs voice | -19.8 dB | -17.8 dB | -16.9 dB |

The cut counts in `work/*/summary.md` are too high (5, 30, 24). The tool read laser flashes, a rewind gag, lighting
changes and fast camera moves as cuts (`img/detected_cuts_check.jpg`, `img/turbine_cut_check.jpg`).

## 1. Script and structure

Three archetypes on the same engine:

| | Fox | GPU | Turbine |
|---|---|---|---|
| Archetype | survival story, predator vs mother | "why can't you just...?" myth-bust | build it yourself, step by step |
| Who drives it | two characters | the viewer's assumption | "you", the builder |
| Hook | a threat and a deadline | a naive question | an absurdly simple recipe |
| Ending | she wins, fox still searching | "good luck" joke | "you've officially built one" |

**Fox**

| Time | Beat | Device |
|---|---|---|
| 0:00 | Babies in the open would be found by sunrise | stakes in the first sentence |
| 0:06 | A burrow smells, so she digs a narrow dead end | obvious answer fails, clever fix |
| 0:20 | The fox gets his head in; shoulders jam | near miss |
| 0:30 | He leaves, but now knows where to look | threat escalates |
| 0:34 | One short visit a day, door sealed with soil | fix 2, with a named label |
| 1:02 | Rain floods the nest; dry grass and huddling | new enemy, fix 3 |
| 1:17 | Fresh digging smells; the fox listens | every fix has a cost |
| 1:34 | Babies grow, move to the warren with many exits | payoff |
| 1:56 | One-line moral, then links-in-bio card | CTA after the story closes |

**GPU**: naive question (0:00), part-count contrast of card, tank and plane (0:09), take it apart (0:17), "draw the
blueprint, right?" and no (0:30), food analogy (0:56), wrong wire = brick (1:00), "say you pull it off", now print it (1:04),
the lithography machine (1:07), "still not done": software (1:40), railway analogy (1:50), three-part recap (1:55), joke
and follow (2:01).

**Turbine**: crude version (0:00), trees block wind so go taller (0:05), leverage so add a foundation (0:12), wind turns so
add yaw (0:22), bad blades so shape and twist (0:30), too slow so add gears (0:55), blades bend so tilt (1:08), lightning (1:20),
noise (1:28), storm so pitch (1:39), hand-out-of-the-car analogy (1:49), finished (2:05).

**Hook anatomy.** The first word is at 0.0 s in all three (measured). Something dramatic is already moving at frame 1:
the mother leaves and the fox appears within about 0.5 s; the GPU's parts fly together; the finished turbine blows apart by
0:00.7 and is rebuilt from a pole (seen, `img/hooks_first_6s.jpg`). Titles ask a question, but only GPU speaks one.

**Retention devices**
- A new problem roughly every 10-15 s, usually opened by "but", "then", "now" or "so".
- Complexity in one bite: one mechanism per beat, then its name ("yaw", "pitch") *after* the viewer has seen it work.
- A household comparison when it gets abstract: bike gears, a burger, a railway, a hand in the wind, balloons.
- Numbers get a physical object: a school bus beside the machine, a tank and a plane beside the card (seen 1:12, 0:11).
- Loops: GPU ends with the card bursting apart as in frame 1; Turbine ends on the finished machine it opened with
  (seen, `img/endings_last_8s.jpg`). Fox doesn't loop visually. Replay peaks sit at the very start and, for Fox and GPU,
  the very end (measured), which fits rewatching.

**Language**: present tense, active verbs, short words, contractions. Fragments for punch. Almost no "I".

**CTA**: 4-5 s at most, always last. Fox: profile card and "links in bio". GPU: "follow for more". Turbine: none.

**The formula** (new example words):
1. Hook, 0-5 s: a threat, a naive question or a too-simple recipe. "Drop a phone in the sea and it dies in minutes. So how
   does a cable survive there for 25 years?"
2. The obvious answer, shown failing.
3. Fix 1, then what fix 1 breaks. Repeat 4-8 times, 8-15 s each: *problem, consequence shown, fix, name of the fix*.
4. One everyday analogy near the hardest idea.
5. The biggest threat, about 75-80% of the way through.
6. Everything combined, back in the opening frame.
7. One-line close, then a CTA under 5 s.

## 2. Pacing

Pace comes from **events and camera moves, not cuts**. Speech barely varies: Fox runs 175-199 wpm in every tenth of the
video (measured). No pause in Fox is over 0.7 s. Most moves go: fly in, brief drift while the thing happens, fly out. The
fly between two places in Fox takes about 1.4 s with a slow settle (seen 0:05.2-0:06.6).

## 3. Shots, framing and layouts

| Composition | Used for | Example |
|---|---|---|
| Side-on cutaway, surface above and inside below | cause above, effect below; the whole Fox video | Fox 0:06 |
| Three-quarter hero view of the object | introducing or finishing a part | GPU 0:00 |
| Macro inside the mechanism | how it works | Turbine 1:02, GPU 1:19 |
| Wide pull-back | comparison, scale, recap | GPU 0:14, 1:58 |
| Top-down | layout, rotation, flat items | GPU 0:23, Turbine 0:29 |
| Low angle on a character | personality, pay-off | Fox 1:52-1:55 |

The subject sits mid-frame, leaving a clean band for text. Each video uses one main set (forest cross-section, workbench,
green field); GPU adds one contrasting set, a white clean room, for the machine.

## 4. Editing

- **Hard cuts**: Turbine only, at 0:12.1, 0:24.0, 1:19.6, 1:27.8, 1:38.8, 1:49.0, 1:54.4, mostly on a new problem.
- **Scene changes without a cut**: white-out (GPU 1:06, 1:40), a pull-back out of a macro (GPU 1:36), day turning to night in
  about 0.4 s (Fox 0:35), rain arriving (Fox 1:02).
- **Gags**: camera flash for "photos" (GPU 0:48), rewind icon undoing the brick (GPU 1:04), freeze (Turbine 1:10).
- **Time is a lighting change**: sunrise, noon, dusk, night and storm happen over the same set.

## 5. Motion graphics and animation

| Element | Entrance | Timing @60 fps | Exit | Evidence |
|---|---|---|---|---|
| Fox caption word | starts at roughly 85% size and grows, no overshoot | ~6 frames | replaced by next word | `img/strip_fox_caption_pop.jpg` |
| GPU / Turbine label | words fade in left to right, in place | ~10-12 frames a word, ~8 apart | fades out word by word | `img/strip_gpu_label_fade.jpg` |
| New part | flies or drops in and seats into place | quick, not stripped | stays in the world | `img/hooks_first_6s.jpg` |
| Part being named | whole part tints lime green, then returns | not stripped | fades back | Turbine 0:11, 1:00 |
| Failure | tints red, or bursts into chunks | not stripped | - | Turbine 0:16, GPU 0:48 |
| Forces | thick outlined 3D arrows, dashed airflow | grow from the source | - | Turbine 0:38 |
| Invisible things | scent as lilac wisps, heat as gold glow, water as blue squiggles | drawn in world | - | Fox 0:06, 1:02, 1:12 |
| Analogy bubble | cream circle with black outline over the part | scales in and out | shrinks | Turbine 1:01 |

## 6. Typography

One family throughout: a heavy, wide grotesque. Closest free match **Archivo Black / Archivo Expanded ExtraBold** (a match,
not confirmed).

- **Fox captions**: every spoken word, one at a time; white `#FEFCFD` with a thick near-black outline; sentence case with
  punctuation; centred at 69% of the height; held 0.27 s; appears 0.14 s before the word (measured).
- **GPU / Turbine labels**: not a transcript. 1-5 lower-case words that compress the idea ("10+ copper layers", "too close",
  "taste ≠ recipe"). Near-black, soft light halo. GPU at 15% of the height; Turbine at 16-17% or about 70%, whichever is clear.
- **Colour rule**: black for neutral, **red** for wrong or dangerous, blue once for the fast gear count.
- Props carry small printed tags: scale, price, "M2 screws" (seen GPU 0:38, 0:59).

## 7. Colour and look

- **Rendering**: 3D models with black ink outlines, flat or two-step shading, crisp coloured shadows (blue on Turbine's grass),
  faint brush and wood-grain texture. Clouds, trees and shrubs are simplified lumps (seen, `img/render_details.jpg`).
- **Code colours**: lime = look here, red = failure, blue = air / water / cool, gold = warmth. Steady across GPU and Turbine.
- **Fox**: earth browns `#906446` `#6C4C3B` `#4C2A1B`, grass `#779B48`; the orange fox is the loudest thing in frame.
- **GPU**: mint wall, blue cutting mat `#8EAEC3`, wood `#D7C6A7`; muted so lime and red stand out.
- **Turbine**: sky `#87B2EB`, grass `#A5DC62`, off-white tower, orange housing; turns grey for the storm.
- Fox is richer than the other two: textured fur, dense grass, acting characters.

## 8. Sound

**Voice**: one male narrator (heard), even in level (loudness range 2.2-3.7 LU, measured). The model's "speech synthesizer" score
is only 0.03-0.05, so it can't say whether the voice is AI.

**Music**: a quiet, pulsing bed under 95-99% of each video, 17-20 dB below the voice. The model leans to "tense suspense music"
(0.47-0.54), then "minimal tech house" (0.25-0.32), with an "inspiring" mood (0.59-0.74) (heard). All three have accents
landing every 2.0 s, which points to the same or a very similar track at about 120 BPM (inferred; the tempo reading itself is
low-confidence, and Turbine read as 99). The Turbine music drops out for about a second at 1:12, around the "freeze" beat (heard).

**Sound effects**: sparse and quiet, and different in each video (heard, model judgement):
- Fox: 3 confident: two pops at 0:43 as the babies' bellies swell, and a whistle at 0:35 as day flips to night.
- GPU: none separated from the music.
- Turbine: 14 confident, mostly chimes as parts snap together (0:00-0:04) and a swoosh at 0:58.

Quiet effects can be hidden in the bed, so treat these as minimums and check by ear.

## 9. Packaging

Title = one curiosity question plus one or two emoji ("Why Can't...", "Why Is...", "What Happens When..."). The Turbine title sells
lightning, which is only 8 s of the video. Descriptions restate the topic; Fox's is written like a story and asks a question.

## 10. Why it works (inferred)

**Load-bearing**: the problem chain, the literal visual for each line, drama in the first second, one coherent world.
**Taste**: this palette, this font, lime as the highlight.

Fox has 3.6x GPU's views and 4.8x Turbine's, in 5 days against 33 and 40. What differs: characters with opposing goals instead of
objects, life-or-death stakes, no jargon, full captions, a richer render. Three videos can't show which of these did it.

## 11. Recreate it

| Element | Build with | Settings | Effort |
|---|---|---|---|
| Script | the formula above | 370-440 words, ~2:00, 200-215 wpm | cheap |
| World | Blender (toon shader + outline) or Three.js / React Three Fiber in Remotion | one set, reusable parts, cutaway faces | heavy |
| Camera | one keyframed camera on named stops | 1-1.5 s eased flights, slow drift at stops | medium |
| Timing | word timestamps from the voiceover | trigger every event on its word | medium |
| Fox captions | Remotion or CapCut word captions | 1 word, white, dark outline, y 69%, 6-frame grow, 0.14 s early | cheap |
| Labels | Remotion or After Effects | 1-5 words, lower case, word-by-word fade, y 15% | cheap |
| Highlights | material colour animation | lime = named, red = failing | cheap |

How shirusekaii builds these isn't known; the tools above are suggestions. The project has no brand or style rules to clash with.

**Suggested first test**: a 15 s piece with one set, one object, one problem and one fix in a single camera move.

## 12. Confidence and open questions

Measured: speech, captions, palette, loudness, stillness. Heard: section 8. Seen: cuts, layouts, motion, loops.
Inferred: font, why it works. Unknown: the creator's tools, whether the voice is synthetic beyond the model's guess,
and how the channel's ordinary videos perform.
One slip in the original: at Turbine 0:51.7 the camera passes through a blade and part of the frame goes black (seen).
