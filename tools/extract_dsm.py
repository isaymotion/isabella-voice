"""Get the exact text the DSM-5-TR app reads aloud, by asking the app itself (its js/listen.js).
usage: python tools/extract_dsm.py <path to DSMVapp> <out.json> ch03 [ch04 ...]   ("all" = every chapter)
Then:  python tools/make_audio.py dsm <out.json> <model.onnx> <voices.bin> --out=<isabella-voice-dsm folder>"""
import sys, json, re, threading, functools, http.server, pathlib
from playwright.sync_api import sync_playwright
app, out, chs = sys.argv[1], sys.argv[2], sys.argv[3:]
voice = (pathlib.Path(__file__).resolve().parent.parent / 'voice.js').read_text()
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=app))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); pg = b.new_context(service_workers='block').new_page()
    pg.route('**/isabella-voice/voice.js', lambda r: r.fulfill(body=voice, content_type='text/javascript'))
    pg.route('**/fonts.g*/**', lambda r: r.abort())
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html#/about'); pg.wait_for_function('!!(window.SP&&SP._app&&SP._app.ready&&SP._app.voiceTrack)')   # ready: chapters are in; voiceTrack: the player is in
    if chs == ['all']: chs = pg.evaluate('SP._app.allChapters().map(c=>c.id)')
    data = pg.evaluate('''chs=>chs.flatMap(c=>["guide","high-yield"].map(k=>{const t=SP._app.voiceTrack(SP._app.chapter(c),k);
      t.sections.forEach(s=>{s.hash=IsabellaVoice.hash(s.items);s.speech=[s.title].concat(s.items).map(IsabellaVoice.say)});return t}))''', chs)
    b.close()
# Recording only: a letter A that is a name ("Criterion A", "F 32 point A") must not be read as the word "a".
# "lettera" is in pronounce.py. The hash is made from the app's own text, so this never affects matching.
NAMED_A = [re.compile(p) for p in (
    r"\b((?:[Cc]riteri(?:on|a)|point|[Tt]ype|[Cc]luster|[Pp]art)(?: [A-Z0-9])* )A\b(?!-[a-z])",
    r"()(?<![\w’])A\b(?=[.,;:)]|’s| \(| 1[1-5](?![-\d])|$)",
    r"()(?<![\w’])A\b(?= (?:to|and|or|plus) [B-Z]\b| mild, B| means )",
    r"((?<=[a-z]) )A\b(?!-[a-z])")]          # a capital A in mid-sentence is always the letter
# Spellings with accents (and one gene) that the recorder cannot look up whole.
RESPELL = {'Khyâl':'khyal', 'khyâl':'khyal', 'Möbius':'mobius', 'Sträussler':'straussler', 'naiveté':'naivete', 'União':'uniao', 'trúng':'trung', 'gió':'gio', 'mòvè':'movay', 'C9orf72':'C 9 orf 72'}
for t in data:
    for s in t['sections']:
        for a, z in RESPELL.items(): s['speech'] = [x.replace(a, z) for x in s['speech']]
for t in data:
    for s in t['sections']:
        for p in NAMED_A: s['speech'] = [p.sub(r'\1lettera', x) for x in s['speech']]
json.dump(data, open(out, 'w'), ensure_ascii=False, indent=1)
print(sum(len(t['sections']) for t in data), 'sections,', sum(len(x) for t in data for s in t['sections'] for x in s['speech']), 'characters')
