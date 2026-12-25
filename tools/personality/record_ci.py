"""Record one Personality chapter and push its clips. Runs on GitHub's computers (.github/workflows/record.yml in the audio repos), or here.
usage: python tools/personality/record_ci.py <chapter> <Personality folder> <audio repo clone> <model.onnx> <voices.bin> [--no-push]
Only sections whose wording changed (or that were never recorded) are made. Several jobs push to the same repo, so each push starts from the newest main."""
import sys, json, subprocess, pathlib, shutil, tempfile, time, random
here = pathlib.Path(__file__).resolve().parent
args = [a for a in sys.argv[1:] if not a.startswith('--')]
ch, app, repo, model, voices = args; repo = pathlib.Path(repo).resolve(); push = '--no-push' not in sys.argv
def git(*a, check=True): return subprocess.run(['git', '-C', str(repo), *a], check=check, capture_output=True, text=True)
MF = 'audio/personality/manifest.json'
def remote_manifest():
    git('fetch', '-q', '--depth=1', 'origin', 'main')
    r = git('show', 'origin/main:' + MF, check=False)
    return json.loads(r.stdout) if r.returncode == 0 else {'app': 'personality', 'voice': 'bf_isabella', 'pace': 0.86, 'available': '', 'tracks': {}}
from label import label
tmp = pathlib.Path(tempfile.mkdtemp())
subprocess.run([sys.executable, here / 'extract.py', app, tmp / 'text.json', ch.replace('ch', '')], check=True)
for t in json.loads((tmp / 'text.json').read_text()):
    key, have = t['key'], remote_manifest()['tracks'].get(t['key'], {})
    todo = [s for s in t['sections'] if have.get(s['id'], [''])[0] != s['hash']]
    ids = {s['id'] for s in t['sections']}
    if not todo and set(have) == ids: print(key, 'is up to date'); continue
    out = tmp / 'out'; shutil.rmtree(out, ignore_errors=True)
    if todo:
        (tmp / 'todo.json').write_text(json.dumps([dict(t, sections=todo)]))
        subprocess.run([sys.executable, here / 'make_audio.py', 'personality', tmp / 'todo.json', model, voices, f'--out={out}'], check=True)
        new = json.loads((out / MF).read_text())['tracks'][key]
        assert set(new) == {s['id'] for s in todo}
    else: new = {}
    for n in range(40):
        man = remote_manifest(); git('checkout', '-q', '-f', '-B', 'main', 'origin/main') if man['tracks'] or git('rev-parse', '-q', '--verify', 'origin/main', check=False).returncode == 0 else None
        tr = man['tracks'].setdefault(key, {})
        for i in list(tr):
            if i in new or i not in ids:
                git('rm', '-q', '--sparse', '--ignore-unmatch', f'audio/personality/{key}/{i}-{tr[i][0]}.mp3', check=False); del tr[i]
        for i, v in new.items():
            f = repo / 'audio/personality' / key / f'{i}-{v[0]}.mp3'; f.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(out / 'audio/personality' / key / f.name, f); tr[i] = v
        man['available'] = label(man['tracks'])
        (repo / MF).parent.mkdir(parents=True, exist_ok=True); (repo / MF).write_text(json.dumps(man, ensure_ascii=False, separators=(',', ':')))
        git('add', '--sparse', '-A', 'audio/personality'); git('commit', '-q', '-m', f'Isabella clips for Personality: {key}')
        if not push: print('not pushed'); break
        r = git('push', '-q', 'origin', 'HEAD:main', check=False)
        if r.returncode == 0: print(key, 'pushed', flush=True); break
        print('push again:', r.stderr.strip()[-200:], flush=True); time.sleep(random.uniform(3, 25))
    else: sys.exit('could not push ' + key)
