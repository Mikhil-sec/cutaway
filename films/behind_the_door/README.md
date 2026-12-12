# Behind the Door

**A 2:31 animated music video about a boy who hides a glowing habit behind his bedroom door, sung happily over the pain, until his friends open it.**

Made for the **Chroma Awards Season 2** (Music Video, Pop & Asia Pop). Every frame was generated with Kling 3.0 from hand-directed keyframes; the song, voices and sound effects are all ElevenLabs.

<p align="center">
  <img src="media/behind_the_door.gif" width="520" alt="Neon dance, the yellow draining from his hoodie, the ghost falls, the ink crash-out, the hands, the dawn rooftop">
</p>

### ▶ [Watch the film (MP4, 2:31)](media/Behind_the_Door.mp4)

English lyrics, burned into the picture as kinetic type.

---

## The story

A 19-year-old with a bright, ordinary life (a rooftop, his friends, Friday nights) is handed a glowing marble with every colour swirling inside. He swallows it and the world turns neon. He dances, he owns the party, and then he slips away and shuts his bedroom door.

The next morning the world is a grey pencil sketch and the yellow drains out of his hoodie. One more dose floods the colour back, but each time it fades faster: the blue is gone by noon, the red is out of his best friend's laugh by two. In the second chorus his grey ghost keeps falling out of his smiling neon body, and only his best friend notices him leave. Behind the door the room melts into ink.

Then a knock: *"Hey… you in there?"* He answers honestly, *"I'm not fine"*, and his friends open the door. The colour that comes back is soft, warm watercolour, not the orb's neon. In the outro his friends sing the orb's hook, *"stay a little longer"*, back to him.

The story and the core ideas are the director's; the film was made with Claude Code as the production crew.

## Five looks, one per state

The style of the picture is his state of mind. Every change of state is a morph: a Kling clip from a start frame in one style to an end frame in the next.

![The five looks](media/styles.jpg)

## How it was made

| Stage | Tool | Notes |
|---|---|---|
| Song | **Eleven Music** (`music_v2_5`) | Generated from a section-by-section composition plan, then repaired with inpainting over five takes. Three voices: him, the female "Orb", and the friends' choir. Reviewed by Muse Wonder, which listens to audio. [Lyrics and the song plan](SONG.md) |
| Cast and keyframes | **Nano Banana 2.1** (via Magnific) | Character sheets for six characters, then two keyframe options per shot, painted from the sheets and the previous location. Every frame was checked by hand for continuity and for one rule: nobody ever looks into the camera. |
| Animation | **Kling 3.0** (via Magnific), 720p, native audio off | 38 clips from approved keyframes, with end frames wherever a landing or a style morph mattered. |
| Ghost falls | Remotion | His grey sketch ghost (the same keyframe, redrawn as white lines on black) is composited over the neon body and tips out on the vocal's stutters, snapping back like a rewind. |
| Lyrics | **Remotion** | Placed and animated by hand from ElevenLabs Scribe word timings: neon words pulsing at 112 BPM, pencil handwriting in the withdrawal, dripping ink in the bridge, warm gold for the friends. |
| Sound | **ElevenLabs** sound effects and Eleven v3 | Door click and slam, the orb's hum and the gulp, ink drips, ghost whooshes, the knock, and the best friend's line. Mixed onto the song with a local limiter. |
| Edit | ffmpeg | Rough cuts with shot IDs burned in for notes; per-shot grading (the crash-out has no colour at all). |

Spend: about 22,650 Magnific credits for every image and clip, and about 10,000 ElevenLabs credits for the song and sound.

The [shot list](SHOTLIST.md) has every shot, its timing, the picks and the rejected takes. The scripts are in this folder: `make_song.py` and `make_take*.py` (the song), `roughcut.py` (cuts with burned-in shot IDs and captions), `make_sfx.py` and `make_mix.py` (sound), and `lyrics/` (the Remotion project).
