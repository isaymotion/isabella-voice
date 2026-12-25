"""The line under Isabella in the voice settings: which chapters are ready. ALL = chapters in the Personality app."""
import re
ALL = 19
def label(tracks):
    chs = sorted({int(re.search(r'\d+', k).group()) for k, v in tracks.items() if k.endswith('/read') and v})
    if len(chs) >= ALL: return 'Every chapter is ready.'
    if not chs: return ''
    return 'Ready for Chapter' + ('s ' if len(chs) > 1 else ' ') + ', '.join(map(str, chs)) + '; other chapters use the device voice.'
