# Bouncehouse studio

A music studio that runs in the browser: generate a beat, edit every note, sing over it with Auto-Tune, mix, export.

## Run it

Browsers block sound files opened straight from disk, so serve the folder:

    cd bouncehouse && python3 -m http.server 8000

Then open http://localhost:8000. There is no build step and nothing to install.

## What is in it

- Split a song: put in a finished track and get vocals, drums, bass, guitar, piano and the rest as separate, editable tracks, with the notes, drum hits, tempo, key and sections filled in. It runs on your own device
- Upload audio files, or a video from your phone's gallery: only its sound is used
- Edit with AI: say what should change ("slow it down and swap the guitar for piano") and the tracks change, as one undo step. Free typing needs the page to be open on claude.ai; the quick buttons and simple phrases work anywhere
- Home screen: every song with its own cover, and a button for each way to start
- Beat maker: 26 styles, three lengths, re-roll one part at a time, or describe the beat in words
- 88 sounds: piano, guitars, basses, strings, brass, winds, mallets, world, voices, synths, 12 drum kits
- Jam: a wall of loops that start and stop on the bar, a pad to sweep the sound, and a button that turns the take into a song
- Hum or beatbox: the recording comes back as notes or drum hits
- Make an instrument: any sound, played on the keys or chopped over 16 pads
- Chord builder: chords that fit the key, nine rhythms, a bass line to match
- Moves: draw volume, filter, pan, reverb and echo over time, or tap Fade in, Build up, Drop out
- Lyrics: paste the words and read them off a big page that follows the song, also while you record. On a split song the lines go where the voice is; timed lyrics (LRC) keep their times; or tap the timing in. Rhymes and syllable counts while you write
- Earlier versions: a copy every few minutes, and going back is undoable
- Guitar and ukulele tuner
- Editors: drum grid with rolls and triplets, piano roll with velocity and chords, vocal pitch editor
- Playable keys, chord pads, a fretboard with a strum pad, and 16 drum pads (mouse, touch or computer keyboard)
- Auto-Tune: live while you sing, or afterwards on a recording. It picks notes from the shape of the whole melody, so a singer who is always a bit flat still lands on the right ones, and it can keep your own vibrato. Twelve presets, one-tap "Make my voice sound good", background noise removal, pick which notes it may use, harmonies, voice size, note-by-note edits
- Arpeggio and hold-to-roll while you play
- Mixer with one-tap balance and a loudness readout, 14 effects per track, mastering styles
- Export to MP3, 24-bit WAV, stems, MIDI, a project file, or a video with moving cover and lyrics

Songs are stored in the browser (IndexedDB). Use Songs, Save file to back one up.

## Code

| File | Job |
| --- | --- |
| `js/music.js` | Scales, chords, beat generator (pure functions) |
| `js/tune.js` | Pitch detection and correction; also runs as a Web Worker and an AudioWorklet |
| `js/instruments.js` | Sample loading, synths, drum synthesis |
| `js/engine.js` | Mixer, transport, microphone, offline rendering, file writers |
| `js/app.js`, `js/editors.js`, `js/panels.js` | Interface |
| `js/splitter.js`, `js/split-worker.js` | Song splitting: runs the models, builds the project, moves recordings to a new tempo or key |
| `js/unmix.js` | Finds hits, notes, tempo, key, bar lines and sections in the separated parts (pure functions) |
| `js/warp.js`, `js/fft.js` | Time stretching and pitch shifting (pure functions) |
| `js/gallery.js` | Takes the sound out of a video without loading the whole file |
| `js/remix.js` | Edit with AI: describes the song, checks and applies the edits that come back |
| `js/home.js` | Home screen, song list and covers, earlier versions, song settings, clip menu |
| `js/live.js` | The jam wall |
| `js/make.js` | Humming, beatboxing, made instruments, chord builder, tuner |
| `js/mix.js` | Moves and mix balance |
| `js/words.js` | The lyrics page, line timing, rhymes |
| `js/video.js` | Share a video |
| `data/rhymes.txt`, `tools/rhymes.mjs` | Rhyme list and the script that builds it |
| `tools/slim_demucs.py`, `tools/slim_umx.py` | Rebuild `models/split.*.bin` and `models/lite.*.bin` |
| `tools/render_sounds.py` | Rebuilds `sounds/` from the soundfont |

## Tests

    node tests/tune.test.js
    node tests/music.test.js
    node tests/split.test.js
    node tests/warp.test.js
    node tests/gallery.test.js                                      # needs ffmpeg
    node tests/ui.shot.js <outdir> <sound1|sound2|sound3|instruments|edit|files|phone|claude>   # needs Playwright
    node tests/more.ui.js <outdir> <sound|make|jam|song|words|tune|video>       # everything from Home to the share video
    node tests/ask.ui.js <outdir>                                   # Edit with AI, with a stand-in for Claude
    node tests/split.ui.js <outdir> [song.wav]                      # splits a song for real, about a minute
    node tests/small.ui.js <outdir> <song>                          # the phone route: light splitter, memory, recovery after a crash
    node tests/gallery.ui.js <outdir>                               # the gallery buttons, needs ffmpeg

## Credits

- Sampled instruments are rendered from FluidR3 GM by Frank Wen, MIT licence (`sounds/LICENSE.txt`)
- MP3 encoding is LAME (lame.sourceforge.net) through lamejs 1.2.1, LGPL

- Rhymes come from the CMU Pronouncing Dictionary and the SCOWL word lists (`data/LICENSES.txt`)

## Splitting: what to expect

- The first song downloads about 60 MB of model, which is then kept in the browser. A computer with a graphics card is quickest. On a plain processor a song takes minutes, and it needs about 2 GB of free memory.
- Phones and small computers (4 GB or less) get a light splitter instead, Open-Unmix: a 27 MB download, about 0.5 GB of memory for a 3.5 minute song, songs up to 5 minutes. It gives vocals, drums, bass and everything else, without guitar and piano of their own. A computer that runs out of memory once is moved to it as well.
- A phone closes the whole app when a page uses too much memory. Heavy steps leave a note first (`App.step`), so the next visit can say what was going on.
- Until you edit a part, it plays the recording taken from the song. Edit its notes or swap the instrument and that part plays app sounds instead. Undo brings the recording back.
- Notes are read by ear and need some fixing, most of all in dense chords.

Models and libraries: Demucs (Meta, MIT), Open-Unmix (Inria, MIT) and Basic Pitch (Spotify, Apache 2.0), see `models/LICENSES.txt`; ONNX Runtime Web (Microsoft, MIT), see `js/vendor/ort/LICENSE.txt`.
