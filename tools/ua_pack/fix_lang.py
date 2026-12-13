"""Шукає й виправляє баги перекладу, яких не ловить build.py, і пише work/lang_fixes.json ({ns: {key: текст}}).
build.py підставляє цей файл останнім (поверх усього).

Що виправляє:
  1. зламані плейсхолдери (%с кирилицею, загублені %s, зайві %3$s) — ручні тексти в FIXES;
  2. Sophisticated Storage: назви без %s (губилась порода дерева);
  3. латинські літери-двійники всередині кириличних слів (cхема, МE) — у текстах модів ru_ru;
  4. назви предметів, що лишились англійською (райдужні блоки Ботанії, жолоби IE тощо).
Запуск: python tools/ua_pack/fix_lang.py  →  потім python tools/ua_pack/build.py
"""
import glob
import json
import os
import re
import zipfile

INST = 'C:/Users/dimak/curseforge/minecraft/Instances/Capitalism'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'work', 'lang_fixes.json')

en, ru = {}, {}
for j in glob.glob(INST + '/mods/*.jar'):
    try:
        z = zipfile.ZipFile(j)
    except Exception:
        continue
    for n in z.namelist():
        m = re.match(r'assets/([^/]+)/lang/(en_us|ru_ru)\.json$', n)
        if not m:
            continue
        try:
            d = json.loads(z.read(n).decode('utf-8-sig'))
        except Exception:
            continue
        (en if m.group(2) == 'en_us' else ru).setdefault(m.group(1), {}).update(
            {k: v for k, v in d.items() if isinstance(v, str)})

fixes = {}


def put(ns, key, text):
    if key in en.get(ns, {}):
        fixes.setdefault(ns, {})[key] = text


# ---- 1. плейсхолдери: за англійським текстом (однакові ключі групою) і поодинокі ключі ----
BY_EN = {
    'theurgy': {
        'Alchemical Sulfur crafted from %s %s %s.': 'Алхімічна сірка, створена з %s %s %s.',
        'Alchemical Niter crafted from Alchemical Sulfur of any %s.': 'Алхімічна селітра, створена з алхімічної сірки будь-якого %s.',
        'Alchemical Salt calcinated from %s.': 'Алхімічна сіль, прожарена з %s.',
    },
}
for ns, m in BY_EN.items():
    for k, v in en.get(ns, {}).items():
        if v in m:
            put(ns, k, m[v])

FIXES = {
    'apotheosis': {'text.apotheosis.touched_by_malice': 'Торкнутий злобою (x%s)'},
    'extrabotany': {'extrabotany.jei.pedestal.tip_exp': '%s досвіду',
                    'extrabotany.jei.pedestal.tip_strikes': '%s ударів',
                    'extrabotany.jei.stonesia.tip_mana_output': 'Генерує %s мани'},
    'ae2': {'chat.ae2.ChannelModeCurrent': 'Поточний режим каналів: %s',
            'ae2.rei_jei_integration.flowing_fluid_name': '%s (тече)',
            'theoneprobe.ae2.channels': 'Каналів: %1$d'},
    'waystones': {'container.waystones.waystone_settings': 'Редагувати %s'},
    'oritech': {'tooltip.oritech.jetpack_fuel': '%f/%f мВ %s'},
    'lightmanscurrency': {'tooltip.lightmanscurrency.slot_machine.roll.once.2': 'Вартість %2$s'},
    'draconicevolution': {
        'module.draconicevolution.proj_penetration.info2': 'Зменшується на 25%% для кожної наступної цілі.',
        'gui.draconicevolution.fusion_craft.ne_tier_injectors': 'Недостатньо інжекторів рівня %s.',
        'gui.draconicevolution.energy_net.io_output_false': 'Приймати з блока',
        'gui.draconicevolution.energy_net.io_output_true': 'Віддавати в блок',
        'gui.draconicevolution.reactor.rs_mode_field.info': 'Видає сигнал від 0 до 15 залежно від сили поля стримування (0–100%): сигнал 1 — понад 10% поля, сигнал 15 — від 90%.',
        'gui.draconicevolution.reactor.rs_mode_fuel.info': 'Видає сигнал від 0 до 15 у міру перетворення палива (0–100%): сигнал 15 — від 90% перетворення.',
        'gui.draconicevolution.reactor.rs_mode_sat.info': 'Видає сигнал від 0 до 15 залежно від насичення (0–100%).',
        'gui.draconicevolution.reactor.sas.info': 'Напівавтоматичне вимкнення. Якщо ввімкнено, реактор сам почне вимикатися, коли температура впаде нижче 2500C, а насичення досягне 99%. Так реактор вимкнеться при несправності або коли його треба дозаправити.',
    },
    'ars_nouveau': {'ars_nouveau.color_gui.green_slider': 'Зелений: %s',
                    'ars_nouveau.color_gui.blue_slider': 'Синій: %s',
                    'ars_nouveau.color_gui.red_slider': 'Червоний: %s',
                    'ars_nouveau.sounds.pitch': 'Висота: %s',
                    'ars_nouveau.sounds.volume': 'Гучність: %s',
                    'ars_nouveau.storage.lectern_too_far': 'Кафедра має бути в межах %s блоків.',
                    'ars_nouveau.storage.inv_too_far': 'Інвентар має бути в межах %s блоків.'},
    'immersiveengineering': {'desc.immersiveengineering.info.bullet.flareColour': 'Колір спалаху: ',
                             'desc.immersiveengineering.info.durability': 'Міцність:',
                             'desc.immersiveengineering.info.colour': 'Колір: ',
                             'desc.immersiveengineering.info.coresample.noTimestamp': 'Зразок узято невідомо коли'},
    'silentgear': {'part.silentgear.type.main': 'Основна'},
    'irons_spellbooks': {'death.attack.irons_spellbooks.divine_smite': '%1$s покараний небесами від %2$s',
                         'death.attack.blood_magic': '%1$s загинув від магії крові %2$s',
                         'death.attack.irons_spellbooks.thunder_step': '%1$s вдарило струмом на шляху %2$s',
                         'death.attack.irons_spellbooks.sonic_boom': '%1$s знищено звуковим вибухом %2$s'},
    'jei': {'jei.config.client.search.creativeTabSearchMode': 'Шукати у вкладках творчого режиму'},
    'create_enchantment_industry': {'create_enchantment_industry.gui.goggles.printing.copy': 'Копіювання:'},
    'twilightforest': {'advancement.twilightforest.naga_armors.desc': 'Створіть %s і %s',
                       'travellers_gear.ability': 'Здатність: %s'},
}
for ns, d in FIXES.items():
    for k, v in d.items():
        put(ns, k, v)
# Apothic Spawners: шанс був «0.4» вписаний текстом замість %s; роздільник беремо з англійського (там \n)
e = en.get('apothic_spawners', {}).get('info.apothic_spawners.capturing')
if e and '%s%%' in e:
    sep = e[e.index('drop their spawn egg.') + len('drop their spawn egg.'):e.index('Drop Rate')]
    put('apothic_spawners', 'info.apothic_spawners.capturing',
        'Зачарування «Захоплення» дає монстрам шанс випустити своє яйце призову.' + sep + 'Шанс: %s%% за рівень')

# ---- 2. Sophisticated Storage: «%s%sBarrel» — 1-й аргумент порода дерева, 2-й пробіл ----
pk = INST + '/resourcepacks/Capitalism_UA/assets/sophisticatedstorage/lang/ru_ru.json'
cur = json.load(open(pk, encoding='utf-8')) if os.path.exists(pk) else {}
for k, v in en.get('sophisticatedstorage', {}).items():
    if '%s%s' not in v or k not in cur:
        continue
    t = re.sub(r'\s*%s', '', cur[k])
    m = re.match(r'(.*?)( [IV]+| \d)?$', t)
    put('sophisticatedstorage', k, m.group(1) + '%2$s%1$s' + (m.group(2) or ''))

# ---- 3. латиниця-двійник у кириличних словах (тексти модів ru_ru; наш пак чистить build.py) ----
LAT2CYR = str.maketrans('aceopxyACEHKMOPTXB', 'асеорхуАСЕНКМОРТХВ')
HOMO = re.compile(r'(?<!§)(?<![%\w$])[A-Za-zА-Яа-яЁёІіЇїЄєҐґ]+')


def dehomo(s):
    def fix(m):
        w = m.group(0)
        if not re.search('[А-Яа-яЁёІіЇїЄєҐґ]', w) or re.search('[A-Za-z]{2}', w):
            return w
        if re.search('[^aceopxyACEHKMOPTXBА-Яа-яЁёІіЇїЄєҐґ]', w):
            return w
        return w.translate(LAT2CYR)
    return HOMO.sub(fix, s)


packall = {}
for f in glob.glob(INST + '/resourcepacks/Capitalism_UA/assets/*/lang/ru_ru.json'):
    packall[f.replace('\\', '/').split('/')[-3]] = json.load(open(f, encoding='utf-8'))
for ns, d in ru.items():
    for k, v in d.items():
        f = dehomo(v)
        if f != v and k not in fixes.get(ns, {}) and k not in packall.get(ns, {}):
            put(ns, k, f)

# ---- 4. назви, що лишились англійською ----
COL = {  # кольори: основа + закінчення ж/с/мн/ч
    'White': ('біл', 'а', 'е', 'і', 'ий'), 'Black': ('чорн', 'а', 'е', 'і', 'ий'),
    'Blue': ('син', 'я', 'є', 'і', 'ій'), 'Brown': ('коричнев', 'а', 'е', 'і', 'ий'),
    'Cyan': ('бірюзов', 'а', 'е', 'і', 'ий'), 'Gray': ('сір', 'а', 'е', 'і', 'ий'),
    'Green': ('зелен', 'а', 'е', 'і', 'ий'), 'Light Blue': ('блакитн', 'а', 'е', 'і', 'ий'),
    'Light Gray': ('світло-сір', 'а', 'е', 'і', 'ий'), 'Lime': ('лаймов', 'а', 'е', 'і', 'ий'),
    'Magenta': ('пурпуров', 'а', 'е', 'і', 'ий'), 'Orange': ('помаранчев', 'а', 'е', 'і', 'ий'),
    'Pink': ('рожев', 'а', 'е', 'і', 'ий'), 'Purple': ('фіолетов', 'а', 'е', 'і', 'ий'),
    'Red': ('червон', 'а', 'е', 'і', 'ий'), 'Yellow': ('жовт', 'а', 'е', 'і', 'ий'),
}
G = {'f': 1, 'n': 2, 'p': 3, 'm': 4}
IRID = {'Dirt': ('земля', 'f'), 'Grass': ('трава', 'f'), 'Leaves': ('листя', 'n'), 'Log': ('колода', 'f'),
        'Planks': ('дошки', 'p'), 'Seeds': ('насіння', 'n'), 'Slab': ('плита', 'f'),
        'Stairs': ('сходи', 'p'), 'Tall Grass': ('висока трава', 'f')}
RAYD = {'f': 'райдужна', 'n': 'райдужне', 'p': 'райдужні', 'm': 'райдужний'}
SINGLE = {
    'Iridescent Lantern': 'Райдужний ліхтар', 'Iridescent Sapling': 'Райдужний саджанець',
    'Iridescent Attunement Altar': 'Райдужний вівтар налаштування',
    'Panzerglass Window': 'Вікно з бронескла', 'Reinforced Concrete': 'Армований бетон',
    'Reinforced Concrete Slab': 'Плита з армованого бетону', 'Reinforced Concrete Tile': 'Армована бетонна плитка',
    'Reinforced Concrete Tile Slab': 'Плита з армованої бетонної плитки',
    'Incandescence Mode': 'Режим розжарення',
    'Reinforced Deorum Blacksmith Gavel': 'Посилений деорумовий ковальський молоток',
    'Guide': 'Посібник', 'Guidebook': 'Посібник', 'Mystical Agriculture Plus Guide': 'Посібник Mystical Agriculture Plus',
    'Reinforced Alloy Essence': 'Есенція посиленого сплаву', 'Reinforced Alloy Seeds': 'Насіння посиленого сплаву',
    'Reinforced Teleposer Focus': 'Посилений фокус телепозера', 'Silent Gear Guide': 'Посібник Silent Gear',
    'Hint of Rebirth': 'Натяк на відродження',
}


def name_uk(v):
    if v in SINGLE:
        return SINGLE[v]
    for c, (stem, *ends) in COL.items():
        if v.startswith(c + ' '):
            rest = v[len(c) + 1:]
            if rest.startswith('Iridescent '):
                noun, g = IRID.get(rest[len('Iridescent '):], (None, None))
                if noun:
                    return (stem + ends[G[g] - 1]).capitalize() + ' ' + RAYD[g] + ' ' + noun
            if rest == 'Sheetmetal Chute':
                return (stem + ends[3]).capitalize() + ' жолоб з листового металу'
    return None


for ns, d in en.items():
    for k, v in d.items():
        if k in ru.get(ns, {}) or not k.startswith(('item.', 'block.')):
            continue
        t = name_uk(v)
        if t and k not in fixes.get(ns, {}):
            put(ns, k, t)

json.dump(fixes, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
print('виправлень:', sum(len(v) for v in fixes.values()), {ns: len(v) for ns, v in fixes.items()})
