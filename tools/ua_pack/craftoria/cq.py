"""Переклад квестів Craftoria (FTB Quests lang/en_us.snbt) українською.

  python cq.py extract   — унікальні тексти → work/todo.json + пакети work/b_NNN.txt («N\tтекст»)
  python cq.py build     — з work/t_*.txt («N\tпереклад») збирає out/uk_ua.snbt і out/ru_ru.snbt
                           (ru_ru = українська, як і в інших збірках Дмитра), перевіряє &-коди й %s

Не перекладаємо: службові назви прихованих квестів («hidden/...», «unlocks/...»), JSON-рядки ({...}),
порожні рядки, рядки без літер. Повторювані тексти перекладаються один раз.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r"C:/Users/dimak/Craftoria/client/config/ftbquests/quests/lang/en_us.snbt"
WORK = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "out")
BATCH = 120

STR = r'"((?:[^"\\]|\\.)*)"'


def parse(path):
    """→ список (key, value), value = str або list[str] (сирі SNBT-рядки без лапок)."""
    lines = open(path, encoding="utf-8").read().splitlines()
    out, i = [], 0
    while i < len(lines):
        l = lines[i]
        m = re.match(r'^\t(\S+): (.*)$', l)
        if not m:
            i += 1
            continue
        key, rest = m.groups()
        if rest == "[":
            items = []
            i += 1
            while lines[i].strip() != "]":
                s = lines[i].strip()
                mm = re.fullmatch(STR, s)
                items.append(mm.group(1) if mm else s)
                i += 1
            out.append((key, items))
        elif rest.startswith("["):
            out.append((key, re.findall(STR, rest)))
        else:
            mm = re.fullmatch(STR, rest)
            out.append((key, mm.group(1) if mm else rest))
        i += 1
    return out


def skip(s):
    t = s.strip()
    if not t or not re.search(r"[A-Za-z]", re.sub(r"&[0-9a-fk-or]", "", t)):
        return True
    if t.startswith("{") and t.endswith("}"):
        return True
    if re.fullmatch(r"[a-z0-9_]+(/[a-z0-9_.\-]+)+", t):
        return True
    return False


def units(entries):
    for key, v in entries:
        if isinstance(v, list):
            for j, s in enumerate(v):
                yield key, j, s
        else:
            yield key, None, v


def extract():
    os.makedirs(WORK, exist_ok=True)
    texts, seen = [], {}
    for key, j, s in units(parse(SRC)):
        if skip(s) or s in seen:
            continue
        seen[s] = len(texts)
        texts.append(s)
    json.dump(texts, open(os.path.join(WORK, "todo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    for b in range(0, len(texts), BATCH):
        with open(os.path.join(WORK, f"b_{b // BATCH:03d}.txt"), "w", encoding="utf-8") as f:
            for n in range(b, min(b + BATCH, len(texts))):
                f.write(f"{n}\t{texts[n]}\n")
    print("унікальних текстів:", len(texts), "пакетів:", (len(texts) + BATCH - 1) // BATCH,
          "символів:", sum(map(len, texts)))


def codes(s):
    return sorted(re.findall(r"&[0-9a-fk-or]|%\d*\$?[sd]|\\n|\{[^{}]*\}", s))


def build():
    texts = json.load(open(os.path.join(WORK, "todo.json"), encoding="utf-8"))
    idx = {t: n for n, t in enumerate(texts)}
    tr, bad = {}, []
    for fn in sorted(os.listdir(WORK)):
        if fn.startswith("t_") and fn.endswith(".txt"):
            for line in open(os.path.join(WORK, fn), encoding="utf-8"):
                line = line.rstrip("\n")
                if "\t" not in line:
                    continue
                n, t = line.split("\t", 1)
                n = int(n)
                if codes(t) != codes(texts[n]):
                    bad.append((n, texts[n], t))
                    continue
                tr[n] = t
    os.makedirs(OUT, exist_ok=True)
    src = open(SRC, encoding="utf-8").read().splitlines()
    res = []
    for l in src:
        def rep(m):
            s = m.group(1)
            n = idx.get(s)
            return '"' + (tr.get(n, s) if n is not None else s) + '"'
        if re.match(r'^\t(\S+): ', l):
            k, rest = l.split(": ", 1)
            res.append(k + ": " + re.sub(STR, rep, rest))
        elif re.fullmatch(r'\t\t' + STR, l):
            res.append(re.sub(STR, rep, l, count=1))
        else:
            res.append(l)
    body = "\n".join(res) + "\n"
    for name in ("uk_ua.snbt", "ru_ru.snbt"):
        open(os.path.join(OUT, name), "w", encoding="utf-8").write(body)
    print("перекладено:", len(tr), "з", len(texts), "проблем:", len(bad))
    for n, a, b in bad[:30]:
        print("BAD", n, "|", a, "|", b)


if __name__ == "__main__":
    {"extract": extract, "build": build}[sys.argv[1]]()
