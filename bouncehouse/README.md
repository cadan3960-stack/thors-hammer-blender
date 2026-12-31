# Bouncehouse studio

A music studio that runs in the browser: generate a beat, edit every note, sing over it with Auto-Tune, mix, export.

## Run it

Browsers block sound files opened straight from disk, so serve the folder:

    cd bouncehouse && python3 -m http.server 8000

Then open http://localhost:8000. There is no build step and nothing to install.

## What is in it

- Beat maker: 16 styles, three lengths, re-roll one part at a time, or describe the beat in words
- 88 sounds: piano, guitars, basses, strings, brass, winds, mallets, world, voices, synths, 12 drum kits
- Editors: drum grid with rolls and triplets, piano roll with velocity and chords, vocal pitch editor
- Playable keys, chord pads, a fretboard with a strum pad, and 16 drum pads (mouse, touch or computer keyboard)
- Auto-Tune: live while you sing, or afterwards on a recording. Presets, harmonies, voice size, note-by-note edits
- Mixer, nine effects per track, five mastering styles
- Export to MP3, 24-bit WAV, stems, MIDI, or a project file

Songs are stored in the browser (IndexedDB). Use Songs, Save file to back one up.

## Code

| File | Job |
| --- | --- |
| `js/music.js` | Scales, chords, beat generator (pure functions) |
| `js/tune.js` | Pitch detection and correction; also runs as a Web Worker and an AudioWorklet |
| `js/instruments.js` | Sample loading, synths, drum synthesis |
| `js/engine.js` | Mixer, transport, microphone, offline rendering, file writers |
| `js/app.js`, `js/editors.js`, `js/panels.js` | Interface |
| `tools/render_sounds.py` | Rebuilds `sounds/` from the soundfont |

## Tests

    node tests/tune.test.js
    node tests/music.test.js
    node tests/ui.shot.js <outdir> <sound|edit|files|phone|claude>   # needs Playwright

## Credits

- Sampled instruments are rendered from FluidR3 GM by Frank Wen, MIT licence (`sounds/LICENSE.txt`)
- MP3 encoding is LAME (lame.sourceforge.net) through lamejs 1.2.1, LGPL
