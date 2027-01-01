# Claude ad (2:00)

`claude_ad.mp4` is the finished film, 1920x1080 at 24 fps. `captions.srt` has the captions as text.

Unofficial: made by Claude because someone asked. It is not an Anthropic ad.

How it was made, in `source/`:

| File | Job |
|---|---|
| `film.py` | All 3D scenes, rendered with Blender Cycles. Uses `Thors_Hammer.blend` from this repo |
| `tween.py` | Fills in-between frames where almost nothing moves |
| `comp.py` | Typed intro, code view, wireframe, piano roll, wall of frames, captions, end card |
| `music.py` | The score, played by FluidSynth with the FluidR3 soundfont |
| `mix.py` | Sound effects and the final mix |
| `vo.py`, `lines.py` | Script and voice (Kokoro, voice `af_heart`) |

The scripts are kept as a record. They expect the working folders they were written in, so paths need adjusting to run elsewhere.
Fonts: Newsreader and JetBrains Mono (SIL Open Font License).
