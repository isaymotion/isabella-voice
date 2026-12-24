"""The line under Isabella in the voice settings: which chapters are ready. ALL = chapters and sub-chapters in KaplanStudy."""
import re
ALL = 84
def name(ch): return '.'.join(str(int(n)) for n in re.findall(r'\d+', ch))
def label(tracks, every=None):
    chs = sorted({k.split('/')[0] for k in tracks}, key=lambda c: [int(n) for n in re.findall(r'\d+', c)])
    if len(chs) >= ALL: return 'Every chapter is ready.'
    if every and len(chs) > len(every) / 2: return 'Ready for every chapter except ' + ', '.join(name(c) for c in every if c not in chs) + '; those use the device voice.'
    return 'Ready for Chapter' + ('s ' if len(chs) > 1 else ' ') + ', '.join(map(name, chs)) + '; other chapters use the device voice.'
