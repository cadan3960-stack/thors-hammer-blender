# ChatGPT vs Claude: the trailer (6:00)

`claude_vs_chatgpt.mp4` is the finished film, 1920x1080 at 24 fps: exactly three minutes each. `captions.srt` has the captions as text.

**Made by Claude, one of the two contenders.** It is not an official ad for ChatGPT or for Claude, and the comparison card is Claude's own opinion, not a test result. It contains flashing lightning.

Both halves get the same length, music and five trials (Speak, Imagine, Build, Know, Work).

## Where the claims come from

ChatGPT (OpenAI pages were read through search results, not opened directly):
- Voice: https://help.openai.com/en/articles/9260256
- Codex and plans: https://help.openai.com/en/articles/11369540 and https://chatgpt.com/pricing
- 900 million weekly users, February 2026: https://techcrunch.com/2026/02/27/chatgpt-reaches-900m-weekly-active-users

Claude:
- Features and plans: https://claude.com/product/overview and https://claude.com/pricing
- Claude Code: https://code.claude.com/docs/en/overview
- No photo generation: https://support.claude.com/en/articles/9002504

## How it was made (`source/`)

| File | Job |
|---|---|
| `script.py`, `vo.py` | Script and voice (Kokoro, a blend of `am_onyx` and `am_michael`) |
| `world.py` | The 3D worlds, rendered with Blender Cycles. Uses `Thors_Hammer.blend` from this repo |
| `post.py` | In-between frames, skies, rain, lightning, flying pages, titles, captions |
| `score.py` | The score, played by FluidSynth with the FluidR3 soundfont |
| `mix2.py` | Sound effects and the final mix |

The scripts are a record. They expect the working folders they were written in, so paths need adjusting to run elsewhere.
Fonts: Cinzel, Newsreader and JetBrains Mono (SIL Open Font License).
