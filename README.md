# Isabella voice

The shared read-aloud player for Dr. Navarro's study apps, plus the recorded Isabella clips.

- `voice.js`: the player. Every app loads this one file from `https://isaymotion.github.io/isabella-voice/voice.js`. Fix it here and all apps get the fix.
- `audio/<app>/<chapter>/<page>/<section>-<hash>.mp3`: one clip per section (32 kbps mono, about 0.24 MB a minute). `manifest.json` lists them.
- `tools/`: `extract.py` gets the exact text from an app, `make_audio.py` records it, `pronounce.py` holds pronunciation fixes.

The device's own voice is the default. Isabella is opt-in and needs internet. The hash in each file name comes from the section's wording: if an app's text changes, that section falls back to the device voice until it is recorded again, so nobody hears outdated content.

## Record or update a chapter

```
pip install kokoro-onnx soundfile playwright     # and ffmpeg
python tools/extract.py ../stahl ch09.json ch09
python tools/make_audio.py stahl ch09.json kokoro-v1.0.onnx voices-v1.0.bin
```

Kaplan: its tools are in `tools/kaplan/` (own word list). Clips are in `isabella-voice-kaplan` and, for later chapters, `isabella-voice-kaplan-2`. `python tools/kaplan/record_ci.py ch10 ../kaplanstudy ../isabella-voice-kaplan <model> <voices>` records what changed in a chapter and pushes it. Both audio repos also have a Record clips job (Actions tab) that does the same on GitHub.

Model files: the `model-files-v1.0` release of github.com/thewh1teagle/kokoro-onnx. Voice `bf_isabella`, pace 0.86. Unchanged sections are skipped. After a pronunciation fix, delete the affected clip and run it again. Add `--phonemes` to check pronunciations without recording.

Shea: its tools are in `tools/shea/` (own word list; `SENSE` in `pronounce.py` handles words with two pronunciations). Clips are in `isabella-voice-shea`, which has the same Record clips job. After a recording, run `python tools/shea/publish.py ../sheatrainer ../isabella-voice-shea`.

Personality: its tools are in `tools/personality/` (own word list in `pronounce.py`; `words_base.py` is a fixed copy of Stahl's). Clips are in `personality-voice`, which has the same Record clips job. After a recording, run `python tools/personality/publish.py ../Personality ../personality-voice`.

DSM-5-TR uses its own extractor, a fixed copy of the recording tools (`tools/dsm`, so other apps' word lists cannot change it) and its own audio repo (`isabella-voice-dsm`):

```
python tools/extract_dsm.py ../DSMVapp ch08.json ch08
python tools/dsm/make_audio.py dsm ch08.json kokoro-v1.0.onnx voices-v1.0.bin --out=../isabella-voice-dsm
```

## Add an app

1. In the app: load `voice.js`, then a small `js/listen.js` that turns the app's content into `{key, title, sections:[{id, title, items}]}` (copy Stahl's as the pattern).
2. In the app's `sw.js`, skip requests for `/isabella-voice/audio/`.
3. Keep this site under 1 GB (the GitHub Pages limit). Stahl alone is about 150 MB; use a second audio repo when needed.

Voice: Kokoro-82M (Apache 2.0). App created by Isabella Navarro, MD. isaymotion@gmail.com

Stahl: all 13 chapters are recorded (`audio/stahl/`). Re-record with the fixed copy in `tools/stahl/` so word lists made for other apps cannot change how Stahl sounds: `python tools/extract.py ../Stahl ch05.json ch05`, then `python tools/stahl/make_audio.py stahl ch05.json kokoro-v1.0.onnx voices-v1.0.bin`.
