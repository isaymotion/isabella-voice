"""Kaplan copy (Dec 24, 2026), so other apps’ word lists cannot change Kaplan clips.
Record Isabella clips for an app and update its manifest.
usage: python tools/make_audio.py <app> <extract.json> <model.onnx> <voices.bin> [--force] [--phonemes] [--out=<other audio repo folder>]
Model files: https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 (kokoro-v1.0.onnx, voices-v1.0.bin)
Needs: pip install kokoro-onnx soundfile, and ffmpeg. Unchanged sections are skipped."""
import sys, re, json, subprocess, pathlib, time
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from pronounce import WORDS, LETTERS, SAY_AS_WORD, PART, SENSE
VOICE, PACE, LANG = 'bf_isabella', 0.86, 'en-gb'
OUT = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--out=')), None)   # another repo's folder, when an app's clips live there
args = [a for a in sys.argv[1:] if not a.startswith('--')]
app, src, model, voices = args; force = '--force' in sys.argv
root = (pathlib.Path(OUT) if OUT else pathlib.Path(__file__).resolve().parent.parent.parent) / 'audio' / app
k = Kokoro(model, voices)
NUM = dict(zip('0123456789', 'zero one two three four five six seven eight nine'.split()))
def esp(s): return k.tokenizer.phonemize(s, LANG)
def initials(tok):
    plural = tok.endswith('s'); t = tok[:-1] if plural else tok
    parts = [LETTERS[c] if c.isalpha() else esp(NUM[c]).strip() for c in t]
    last = max(i for i, c in enumerate(t) if c.isalpha())
    def stress(p, mark): return p if any(m in p for m in 'ˈˌ') else re.sub(r'(?=[aeiəɛɑɒɔʊuɪʌ])', mark, p, count=1)
    out = ''.join(stress(p, 'ˈ' if i == last else 'ˌ') if t[i].isalpha() else ' ' + p for i, p in enumerate(parts)).strip()
    if plural: out += 'ɪz' if out[-1] in 'sʃ' else 'z'
    return out
TOK = re.compile(r"NaV1\.8|\bA (?=beta|delta)|\b(?=[A-Z0-9]*[A-Z])[A-Z0-9]{2,}s?\b|\b[A-Z]\b(?!')|[A-Za-zÀ-ž]+")   # À-ž: names such as Köhler stay whole
def plural(ip): return 'ɪz' if ip[-1] in 'sʃzʒ' else 's' if ip[-1] in 'ptkfθ' else 'z'
SYMBOLS = [(r'\b([Bb]ipolar|Schedule|[Tt]ype) I\b', r'\1 1'), (r'\bIII(,| and) IV\b', r'III\1 4'), (r'(?<=[A-Za-z])-(?=\d)', ' '), (r'\s\+\s?', ' plus '), (r'(\d)\+', r'\1 plus'), (r'<\s*', 'less than '), (r'>\s*', 'more than '), (r'\s*≈\s*', ' is about '), (r'~\s*', 'about '),
           (r'\s*×\s*', ' times '), ('σ', 'sigma '), ('ρ', 'rho '), ('π', 'pi '), ('θ', 'theta '), ('ε', 'epsilon '), (r'[µμ]g\b', 'micrograms'), (r'\s*/\s*', ', '), ('…', ', ')]
def phonemes(s):
    for a, b in SENSE + SYMBOLS: s = re.sub(a, b, s)
    out, plainbuf, pos = [], '', 0
    def flush():
        nonlocal plainbuf
        if plainbuf.strip():
            ph = esp(plainbuf).strip()
            if re.search(r'(?:^|\W)a\s*$', plainbuf): ph = re.sub(r'ˈeɪ$', 'ɐ', ph)
            lead = '' if plainbuf[0] in ',.;:!?)-' else ' '
            out.append(lead + ph)
        elif plainbuf: out.append(' ')
        plainbuf = ''
    for m in TOK.finditer(s):
        if m.start() < pos: continue   # the s of a possessive ("DSM’s") was already said
        w = m.group(); plainbuf += s[pos:m.start()]; pos = m.end(); ip = None
        if w in PART: ip = PART[w]
        elif w == 'A ' : ip = 'ˌeɪ '
        elif w.lower() in WORDS and not (w.isupper() and w.lower() not in ('gaba',)): ip = WORDS[w.lower()]
        elif not w.isupper() and w.lower().endswith('s') and w.lower()[:-1] in WORDS: ip = WORDS[w.lower()[:-1]]; ip += plural(ip)
        elif re.fullmatch(r'[A-Z0-9]{2,}s?', w) and w not in SAY_AS_WORD: ip = initials(w)
        elif re.fullmatch(r'[A-Z]', w) and w not in ('A', 'I'): ip = re.sub(r'(?=[aeiəɛɑɒɔʊuɪʌ])', 'ˈ', LETTERS[w], count=1) if 'ˈ' not in LETTERS[w] else LETTERS[w]
        if ip is None: plainbuf += w
        else:
            if s[pos:pos+2] in ("’s", "'s"): ip += plural(ip); pos += 2
            tail = plainbuf[-1:] ; flush(); out.append(('' if tail in ('(', '-') else ' ') + ip)
    plainbuf += s[pos:]; flush()
    t = re.sub(r'\s+', ' ', ''.join(out)).replace('( ', '(').strip()
    return re.sub(r'\s+([,.;:!?)])', r'\1', t)
data = json.load(open(src))
if '--phonemes' in sys.argv:
    for t in data:
        for s in t['sections']:
            for x in s['speech']: print(x, '\n   ', phonemes(x))
    sys.exit()
def record(items):
    au = []; sr = 24000
    for i, x in enumerate(items):
        ph = phonemes(x)
        a, sr = k.create(ph, voice=VOICE, speed=PACE, lang=LANG, is_phonemes=True)
        au += [a, np.zeros(int(sr * (.7 if i == 0 else .4)), dtype=a.dtype)]
    return np.concatenate(au), sr
mf = root / 'manifest.json'
man = json.loads(mf.read_text()) if mf.exists() else {'app': app, 'voice': VOICE, 'pace': PACE, 'available': '', 'tracks': {}}
for t in data:
    d = root / t['key']; d.mkdir(parents=True, exist_ok=True); tr = man['tracks'].setdefault(t['key'], {})
    for s in t['sections']:
        f = d / f"{s['id']}-{s['hash']}.mp3"
        if f.exists() and not force and tr.get(s['id'], [''])[0] == s['hash']: continue
        t0 = time.time(); a, sr = record(s['speech'])
        for old in d.glob('*.mp3'):
            if old.name[:-13] == s['id'] : old.unlink()
        wav = d / 'tmp.wav'; sf.write(wav, a, sr)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', 'loudnorm=I=-18:TP=-2', '-ar', '24000', '-ac', '1', '-b:a', '32k', f], check=True); wav.unlink()
        tr[s['id']] = [s['hash'], round(len(a) / sr), f.stat().st_size]
        mf.write_text(json.dumps(man, ensure_ascii=False, separators=(',', ':')))
        print(t['key'], s['id'], f'{len(a)/sr:.0f}s audio', f'{f.stat().st_size//1024} KB', f'{time.time()-t0:.0f}s to make', flush=True)
    keep = {s['id'] for s in t['sections']}
    for gone in [i for i in tr if i not in keep]:
        for old in d.glob(gone + '-*.mp3'): old.unlink()
        del tr[gone]
chs = sorted({tuple(map(int, re.findall(r'\d+', key.split('/')[0]))) for key in man['tracks'] if re.match(r'ch\d+', key)})   # ch21-3 is Chapter 21.3
if chs: man['available'] = 'Ready for Chapter' + ('s ' if len(chs) > 1 else ' ') + ', '.join('.'.join(map(str, c)) for c in chs) + '; other chapters use the device voice.'
mf.write_text(json.dumps(man, ensure_ascii=False, separators=(',', ':')))
