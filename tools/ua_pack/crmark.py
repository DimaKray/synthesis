"""Розгортає скорочену розмітку книжок (рядки «id\\tтекст»):
<r:..> <p:..> <b:..> <g:..> <a:..> <k:..> <y:..> <n:..> <m:..> <q:..> <h:..> <u:..> <i:..> <ffaa00:..> — кольори; «¶» — абзац, «¬» — новий рядок, «~» — порожній рядок;
«¤» — наступне порожнє посилання [](…) з оригіналу, «¤5» — п'ять наступних через кому; «[Назва]¤» — адреса наступного посилання з назвою.
Запуск: python crmark.py < скорочений.txt > crwork/t_NNN.txt"""
import json, os, re, sys
C = {'r': '8B0000', 'p': '4A0080', 'b': 'B8860B', 'g': '2E8B57', 'a': 'AA00AA', 'k': '55FF55',
     'y': 'ad03fc', 'n': '00AA00', 'm': 'FF55FF', 'q': 'bb00bb', 'h': '449900', 'u': '495b24', 'i': '2c2e8e'}
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crwork')
by = {str(v): k for k, v in json.load(open(os.path.join(W, 'ids.json'), encoding='utf-8')).items()}


def one(line):
    if '\t' not in line:
        return line
    i, s = line.split('\t', 1)
    src = by.get(i, '')
    empty = re.findall(r'\[\]\([^)]*\)', src)
    named = re.findall(r'\[[^\]]+\]\(((?:entry|category|item|https?)[^)]*)\)', src)
    s = re.sub(r'<([rpbgakynmqhui]|[0-9a-fA-F]{6}):([^<>]*)>', lambda m: '[#](%s)%s[#]()' % (C.get(m.group(1), m.group(1)), m.group(2)), s)

    def rep(m):
        try:
            if m.group(1):
                return '](' + named.pop(0) + ')'
            return ', '.join(empty.pop(0) for _ in range(int(m.group(2) or 1)))
        except IndexError:
            print('забагато ¤:', i, file=sys.stderr)
            return '¤'
    s = re.sub(r'(\])¤|¤(\d*)', rep, s)
    return i + '\t' + s.replace('¶', r'\\\n\\\n').replace('¬', r'\\\n').replace('~', r'\n\n')


text = sys.stdin.buffer.read().decode('utf-8').replace('\r', '')
sys.stdout.buffer.write('\n'.join(one(x) for x in text.split('\n')).encode('utf-8'))
