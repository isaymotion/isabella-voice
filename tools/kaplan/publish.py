"""Join the two audio repos into the one manifest the Kaplan app reads (part 1's), then push it. Also starts the Pages update,
because pushes made by the Record clips job do not start one. Run after any recording in either repo.
usage: python tools/kaplan/publish.py <KaplanStudy folder> <isabella-voice-kaplan clone> <isabella-voice-kaplan-2 clone>"""
import sys, json, re, subprocess, pathlib
from label import label
app, one, two = map(pathlib.Path, sys.argv[1:])
SECOND, MF = 'https://isaymotion.github.io/isabella-voice-kaplan-2/', 'audio/kaplan/manifest.json'
every = re.findall(r"id: '(ch[\d-]+)'", (app / 'data/chapters.js').read_text())
def git(r, *a): return subprocess.run(['git', '-C', str(r), *a], check=True, capture_output=True, text=True).stdout
for r in (one, two): git(r, 'pull', '-q', '--rebase', 'origin', 'main')
a, b = (json.loads((r / MF).read_text()) if (r / MF).exists() else {'tracks': {}} for r in (one, two))
for k in list(a.get('bases', {})): a['tracks'].pop(k, None)
a['bases'] = {k: SECOND for k in b['tracks']}; a['tracks'].update(b['tracks']); a['available'] = label(a['tracks'], every)
missing = [(r, k, i) for r, m in ((one, {k: v for k, v in a['tracks'].items() if k not in a['bases']}), (two, b['tracks'])) for k, t in m.items() for i, v in t.items() if not (r / 'audio/kaplan' / k / f'{i}-{v[0]}.mp3').exists()]
if missing: sys.exit(f'{len(missing)} clips are in a manifest but not in the repo, e.g. {missing[0]}')
(one / MF).write_text(json.dumps(a, ensure_ascii=False, separators=(',', ':')))
b['available'] = 'Part 2 of the Kaplan clips'
if b['tracks']: (two / MF).write_text(json.dumps(b, ensure_ascii=False, separators=(',', ':')))
for r in (one, two):
    git(r, 'add', '-A'); git(r, 'commit', '-q', '--allow-empty', '-m', 'Publish: ' + a['available'][:120]); git(r, 'push', '-q', 'origin', 'HEAD:main')
print(len({k.split('/')[0] for k in a['tracks']}), 'of', len(every), 'chapters;', a['available'])
