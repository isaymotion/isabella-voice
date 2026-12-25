"""Get the exact text an app reads aloud, by asking the app itself.
usage: python tools/extract.py <path to app repo> <out.json> ch09 [ch10 ...]"""
import sys, json, threading, functools, http.server, pathlib
from playwright.sync_api import sync_playwright
app, out, chs = sys.argv[1], sys.argv[2], sys.argv[3:]
voice = (pathlib.Path(__file__).resolve().parent.parent / 'voice.js').read_text()
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=app))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(service_workers='block').new_page()
    pg.route('**/isabella-voice/voice.js', lambda r: r.fulfill(body=voice, content_type='text/javascript'))
    pg.route('**/fonts.g*/**', lambda r: r.abort())
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html#/about'); pg.wait_for_function('!!(window.SP&&SP._app&&SP._app.ready&&SP._app.voiceTrack)')   # ready: chapters are in; voiceTrack: the player is in
    data = pg.evaluate('''chs=>chs.flatMap(c=>["guide","high-yield"].map(k=>{const t=SP._app.voiceTrack(SP._app.chapter(c),k);
      t.sections.forEach(s=>{s.hash=IsabellaVoice.hash(s.items);s.speech=[s.title].concat(s.items).map(IsabellaVoice.say)});return t}))''', chs)
    b.close()
json.dump(data, open(out, 'w'), ensure_ascii=False, indent=1)
print(sum(len(t['sections']) for t in data), 'sections')
