"""Звіряє адреси посилань у перекладах книжок з оригіналом. python crlinks.py crwork/t_028.txt ..."""
import json, re, sys
by = {str(v): k for k, v in json.load(open('crwork/ids.json', encoding='utf-8')).items()}
P = re.compile(r'\]\(((?:item|entry|https?|category)[^)]*)\)'); C = re.compile(r'\[#\]\((\w+)\)'); n = 0
for f in sys.argv[1:]:
    for l in open(f, encoding='utf-8'):
        if '\t' not in l: continue
        i, s = l.rstrip('\n').split('\t', 1)
        for p in (P, C):
            a, b = p.findall(by.get(i, '')), p.findall(s)
            if sorted(a) != sorted(b): n += 1; print(f, i, a, '->', b)
print('розбіжностей посилань і кольорів:', n)
