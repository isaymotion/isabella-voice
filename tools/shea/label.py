"""The line under Isabella in the voice settings: which chapters are ready. ALL = chapters with a study guide in sheatrainer."""
import re
ALL = 18
def label(tracks):
    chs = sorted({int(re.search(r'\d+', k).group()) for k in tracks})
    if len(chs) >= ALL: return 'Every chapter is ready.'
    return 'Ready for Chapter' + ('s ' if len(chs) > 1 else ' ') + ', '.join(map(str, chs)) + '; other chapters use the device voice.'
