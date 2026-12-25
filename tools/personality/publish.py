"""Check that every clip in Personality's manifest is in the repo and matches the app text, then push one commit so GitHub Pages updates
(pushes made by the Record clips job do not start a Pages update). Run after any recording.
usage: python tools/personality/publish.py <Personality folder> <personality-voice clone>"""
import sys, json, subprocess, pathlib, tempfile
from label import label
here = pathlib.Path(__file__).resolve().parent; app, repo = map(pathlib.Path, sys.argv[1:]); MF = 'audio/personality/manifest.json'
def git(*a): return subprocess.run(['git', '-C', str(repo), *a], check=True, capture_output=True, text=True).stdout
git('pull', '-q', '--rebase', 'origin', 'main')
man = json.loads((repo / MF).read_text()); files = set(git('ls-files', 'audio/personality').split('\n'))
out = pathlib.Path(tempfile.mkdtemp()) / 'all.json'; subprocess.run([sys.executable, here / 'extract.py', app, out, 'all'], check=True)
want = {(t['key'], s['id'], s['hash']) for t in json.loads(out.read_text()) for s in t['sections']}
have = {(k, i, v[0]) for k, t in man['tracks'].items() for i, v in t.items()}
lost = [c for c in have if 'audio/personality/%s/%s-%s.mp3' % c not in files]
if lost: sys.exit(f'{len(lost)} clips are in the manifest but not in the repo, e.g. {lost[0]}')
for c in sorted(want - have): print('not recorded (device voice):', *c[:2])
man['available'] = label(man['tracks']); (repo / MF).write_text(json.dumps(man, ensure_ascii=False, separators=(',', ':')))
git('add', '-A'); git('commit', '-q', '--allow-empty', '-m', 'Publish: ' + man['available'][:120]); git('push', '-q', 'origin', 'HEAD:main')
print(len(want & have), 'of', len(want), 'sections recorded;', man['available'])
