# Six Minutes to Mom

A 6-minute 3D cartoon. Someone forgot their mom's birthday, she arrives in six minutes, and two AIs
share a chess clock to fix it. ChatGPT and Claude each get exactly 3:00.

- `six-minutes-to-mom.mp4`: the film (1080p, 24 fps, sound, captions on screen)
- `captions.srt`: captions as a separate file
- `characters.blend`: every character and prop, sculpted for this film. Open it in Blender.
- `source/`: script, modelling, animation, music, sound effects and mix

Made by Claude. Unofficial parody, not an ad from OpenAI or Anthropic. ChatGPT's and Claude's
looks and voices here are made up, and so are all the facts about gravel.

## Made with free tools

Blender (sculpted characters, props and the room), three.js (animation), Kokoro (voices),
FluidSynth with the FluidR3 GM sound bank (original score), Python (sound effects and mix),
FFmpeg, and the Fredoka font. The hammer is the one from `Thors_Hammer.blend` in this repository.
The tune the toaster sings is traditional and in the public domain.

## Rebuild

Run in this order from `source/`: `cast.py` and `props.py` (models), `room.py` (backgrounds),
`vo.py`, `timeline.py`, `score.py`, `mix.py`, then bundle `web/main.js` with esbuild and run
`web/shoot.cjs`. Paths may need adjusting; the scripts are included for reference.
