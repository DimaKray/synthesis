"""Тексти, вшиті в дані модів Craftoria без мовних ключів (дерева навичок, досягнення, зілля в скринях, картки ритуалів).
Бере файл із kubejs/data збірки або з jar, міняє лише текст і кладе копію в pack/craftoria/kubejs/data.
Ключі скарбниць When Dungeons Arise і рупії НЕ перекладаємо: сховище впізнає ключ за назвою."""
import collections, glob, io, json, os, re, sys, zipfile
I = 'C:/Users/dimak/curseforge/minecraft/Instances/Craftoria/'
SRC = 'C:/Users/dimak/Craftoria/client/kubejs/data/'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../pack/craftoria/kubejs/data/')
NS = {'adventurer_skills', 'irons_skills', 'oathboundrelics', 'apotheosis', 'spectrum', 'neovitae', 'dungeons_arise', 'hopo', 'structory_towers', 'betterstrongholds'}
KEYS = {'title', 'description', 'extra_description', 'name', 'text', 'custom_name', 'custom_data', 'lore'}
D = dict(l.split('\t') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crdata.tsv'), encoding='utf-8').read().split('\n') if '\t' in l)
STAT = {'Movement Speed': 'до швидкости руху', 'Stamina': 'до витривалости', 'Luck': 'до удачі', 'Jump Strength': 'до сили стрибка', 'Anvil Repair Cost': 'до ціни ремонту в ковадлі',
        'Pickaxe Speed': 'до швидкости кирки', 'Axe Speed': 'до швидкости сокири', 'Shovel Speed': 'до швидкости лопати', 'Fortune': 'до талану', 'Magic Damage & Resistance': 'до магічної шкоди й захисту від неї',
        'Pickaxe, Axe & Shovel Speed': 'до швидкости кирки, сокири й лопати', 'Healing': 'до лікування', 'Melee Damage': 'до шкоди зблизька', 'Armor Penetration': 'до пробиття броні', 'Attack Speed': 'до швидкости атаки',
        'Ranged Damage': 'до шкоди здалеку', 'Projectile Speed': 'до швидкости снарядів', 'Magic Damage': 'до магічної шкоди', 'Resistance': 'до стійкости', 'Ranged Resistance': 'до захисту від снарядів', 'Magic Resistance': 'до захисту від магії',
        'Armor': 'до броні', 'Pet Damage': 'до шкоди улюбленців', 'Pet Resistance': 'до стійкости улюбленців', 'Experience Orb Gain': 'до досвіду зі сфер',
        'Diamond and Emerald': 'алмазів і смарагдів', 'Golden Carrot': 'золоті моркви', 'Arrow': 'стріли', 'Strength Potion': 'зілля сили', 'Enchanted Golden Apple': 'зачароване золоте яблуко',
        'Splash Potion of Weakness': 'вибухові зілля слабкости', 'Potion of Regeneration': 'зілля відновлення', 'Potion of Turtle Master': 'зілля майстра-черепахи', 'Bone': 'кісток', 'Experience Bottle': 'пляшечок досвіду',
        'Spell Power': 'до сили заклять', 'Mana Regen': 'до відновлення мани', 'Spell Resist': 'до стійкости до заклять', 'Cooldown Reduction': 'до скорочення перезаряджання', 'Max Mana': 'до запасу мани',
        'Blood Magic Power': 'до сили магії крові', 'Ender Magic Power': 'до сили магії Енду', 'Evocation Magic Power': 'до сили магії виклику', 'Fire Magic Power': 'до сили магії вогню', 'Holy Magic Power': 'до сили магії святости',
        'Ice Magic Power': 'до сили магії льоду', 'Lightning Magic Power': 'до сили магії блискавки', 'Nature Magic Power': 'до сили магії природи', 'Eldritch Spell Power': 'до сили проклять'}
RIT = [('Activation Cost:', 'Ціна активації:'), ('Crystal:', 'Кристал:'), ('Upkeep:', 'Утримання:'), ('Cost:', 'Ціна:'), ('Rune Requirements:', 'Потрібні руни:'), ('Total:', 'Разом:'),
       ('Awakened Activation Crystal', 'пробуджений кристал активації'), ('Weak Activation Crystal', 'слабкий кристал активації'), ('EV per use', 'EV за раз'), ('EV/sec', 'EV/с'), ('EV/tick', 'EV/тік')]
STONE = {'Tenebrae': 'тенебре', 'Fire': 'вогню', 'Earth': 'землі', 'Air': 'повітря', 'Water': 'води'}
miss = collections.Counter()


def plural(n, one, few, many):
    n = abs(int(n))
    return many if n % 100 in range(11, 15) else one if n % 10 == 1 else few if n % 10 in (2, 3, 4) else many


def line(s):
    m = re.fullmatch(r'((?:§.)*)([+-][\d.]+%?) (.+)', s)
    if m:
        if m[3] in ('Heart', 'Hearts'):
            return f"{m[1]}{m[2]} {plural(m[2], 'серце', 'серця', 'сердець')}"
        if m[3] in STAT:
            return f'{m[1]}{m[2]} {STAT[m[3]]}'
    m = re.fullmatch(r'Cost: (\d) Points', s)
    if m:
        return 'Ціна: %s %s' % (m[1], plural(m[1], 'очко', 'очки', 'очок'))


def tr(s):
    if s in D:
        return D[s]
    if s.startswith('[#](8B0000)Activation'):
        for a, b in RIT:
            s = s.replace(a, b)
        s = re.sub(r'(\d+)x (\w+) Ritual Stone', lambda m: f'{m[1]}x ' + ('Порожній ритуальний камінь' if m[2] == 'Blank' else f'Ритуальний камінь {STONE[m[2]]}'), s)
        s = re.sub(r'every (\d+) ticks', lambda m: f"кожні {m[1]} {plural(m[1], 'тік', 'тіки', 'тіків')}", s)
        return re.sub(r'(\d+) runes', lambda m: f"{m[1]} {plural(m[1], 'руна', 'руни', 'рун')}", s)
    p = [(line(x) or D.get(x) or (x if re.fullmatch('(§.)*', x) else None)) for x in s.split('\n')]
    return None if None in p else '\n'.join(p)


def walk(o, key, f):
    if isinstance(o, dict):
        for k in o:
            nk = k if k in KEYS else (key if k in ('contents', 'extra') else None)
            if isinstance(o[k], str):
                o[k] = one(o[k], nk, f)
            else:
                walk(o[k], nk, f)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            if isinstance(v, str):
                o[i] = one(v, key, f)
            else:
                walk(v, key, f)


def one(s, key, f):
    if not key or not re.search('[A-Za-z]{3}', s) or re.fullmatch(r'[a-z0-9_.:/#\-]+', s):
        return s
    if s[:1] in '{[' and '"' in s:
        try:
            j = json.loads(s)
        except ValueError:
            j = None
        if isinstance(j, (dict, list)):
            b = json.dumps(j); walk(j, key, f)
            return s if json.dumps(j) == b else json.dumps(j, ensure_ascii=False)
    t = tr(s)
    if t is None and not re.search('[А-Яа-я]', s) and not re.match(r'(book|recipeGroup|item|block|entity|advancements?|spectrum|neovitae|config)\.\w', s):
        miss[s] += 1
    return s if t is None else t


files = {}
def scan(z):
    for n in z.namelist():
        if n.endswith('.jar'):
            scan(zipfile.ZipFile(io.BytesIO(z.read(n)))); continue
        m = re.match(r'data/([^/]+)/(.+\.json)$', n)
        if m and m[1] in NS and '/recipe' not in n and '/tags/' not in n:
            files[m[1] + '/' + m[2]] = z.read(n).decode('utf-8-sig')
for j in glob.glob(I + 'mods/*.jar'):
    if re.search('adventurerskills|irons_spells_dyn|oathbound|Apotheosis-|spectrum-|neovitae|DungeonsArise-|Hopo|Structory|YungsBetterStr', j):
        scan(zipfile.ZipFile(j))
for f in glob.glob(SRC + '**/*.json', recursive=True):
    r = os.path.relpath(f, SRC).replace('\\', '/')
    if r.split('/')[0] in NS:
        files[r] = open(f, encoding='utf-8-sig').read()
n = collections.Counter()
for r, raw in sorted(files.items()):
    try:
        a = json.loads(raw); b = json.loads(raw)
    except ValueError:
        continue
    walk(b, None, r)
    if a != b:
        p = OUT + r; os.makedirs(os.path.dirname(p), exist_ok=True)
        json.dump(b, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=2); n[r.split('/')[0]] += 1
print('файлів:', dict(n)); print('не перекладено:', len(miss)); [print('  ', json.dumps(k, ensure_ascii=False)[:150]) for k in miss]

# самоперевірка: відрізнятися можуть лише рядки, перекладені тексти — з кирилицею
def cmp(a, b, p=''):
    if isinstance(a, str) and isinstance(b, str):
        if a != b and not re.search('[А-Яа-яіїє]', b):
            print('ПІДОЗРІЛО', p, b[:80])
    elif type(a) != type(b) or (isinstance(a, (dict, list)) and len(a) != len(b)):
        print('СТРУКТУРА', p)
    elif isinstance(a, dict):
        if list(a) != list(b):
            print('КЛЮЧІ', p)
        for k in a:
            cmp(a[k], b[k], f'{p}/{k}')
    elif isinstance(a, list):
        for i, (x, y) in enumerate(zip(a, b)):
            cmp(x, y, f'{p}/{i}')
    elif a != b:
        print('ЗНАЧЕННЯ', p)
c = 0
for f in glob.glob(OUT + '**/*.json', recursive=True):
    r = os.path.relpath(f, OUT).replace('\\', '/')
    cmp(json.loads(files[r]), json.load(open(f, encoding='utf-8')), r); c += 1
print('перевірено файлів:', c)
