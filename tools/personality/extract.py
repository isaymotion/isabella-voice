"""Exact text the Personality app reads aloud, by asking the app itself.
usage: python tools/personality/extract.py <path to app repo> <out.json> 1 [2 ...]   (chapter numbers, or all)"""
import sys, json, threading, functools, http.server, pathlib
from playwright.sync_api import sync_playwright
app, out, chs = sys.argv[1], sys.argv[2], range(1, 20) if sys.argv[3:] == ['all'] else [int(c) for c in sys.argv[3:]]
voice = (pathlib.Path(__file__).resolve().parents[2] / 'voice.js').read_text()
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=app))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(service_workers='block').new_page()
    pg.route('**/isabella-voice/voice.js', lambda r: r.fulfill(body=voice, content_type='text/javascript'))
    pg.route('**/fonts.g*/**', lambda r: r.abort())
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html#/about'); pg.wait_for_function('window.PTT_VOICE_TRACK && window.IsabellaVoice')
    data = pg.evaluate('''chs=>chs.flatMap(n=>["read","high-yield"].map(k=>{const t=PTT_VOICE_TRACK(n,k);
      t.sections.forEach(s=>{s.hash=IsabellaVoice.hash(s.items);s.speech=[s.title].concat(s.items).map(IsabellaVoice.say)}); return t}))''', list(chs))
    b.close()
json.dump(data, open(out, 'w'), ensure_ascii=False)
print(sum(len(t['sections']) for t in data), 'sections', sum(len(' '.join(s['speech']).split()) for t in data for s in t['sections']), 'words')
