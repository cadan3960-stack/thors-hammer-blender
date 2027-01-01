# Edit kit

Turns a folder of clips and a song into a one-minute beat-synced edit: giant glowing intro letters,
words that pop in one at a time, a slow breather, a fast montage, an inverted strobe, then a title card.

1. Put your clips in `my_clips/` (mp4, mov, mkv, webm). Long files are split into shots automatically; 20+ shots looks best.
2. Put your own lines in `words.txt`. The format is explained at the top of that file.
3. Run:

```
pip install opencv-python-headless numpy pillow librosa soundfile scipy    # ffmpeg is also needed
python3 make_edit.py --clips my_clips --song song.mp3 --title "YOUR NAME" --out edit.mp4
```

| Option | What it does |
|---|---|
| `--seed 2` | a different choice of shots |
| `--start 42` | start the song at 42 s (by default its biggest rise is lined up with the montage) |
| `--size 1080x1920` | vertical; `1920x1080` for full HD |

To change the pacing or effects, edit `timeline()` in `make_edit.py`. Lengths are in beats.

The strobe section flashes quickly, so add a flashing-lights warning when you post.

`demo/make_demo_assets.py` generates the original footage and music used for the demo. Fonts: Anton and Bebas Neue (SIL OFL, licences in `fonts/`).
