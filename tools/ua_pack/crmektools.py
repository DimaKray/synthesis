"""Craftoria: налаштування Mekanism Tools (однакові фрази для кожного матеріалу) → crwork/t_mektools.txt."""
import json, os, re
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crwork')
ids = json.load(open(W + '/ids.json', encoding='utf-8'))
M = {'Bronze': 'бронза', 'Lapis Lazuli': 'лазурит', 'Osmium': 'осмій', 'Refined Glowstone': 'очищений світлокамінь',
     'Refined Obsidian': 'очищений обсидіан', 'Steel': 'сталь'}
T = {'boots': 'чоботи', 'chestplates': 'нагрудники', 'helmets': 'шоломи', 'leggings': 'поножі', 'axes': 'сокири', 'hoes': 'мотики',
     'paxels': 'паксели', 'pickaxes': 'кирки', 'shovels': 'лопати', 'swords': 'мечі', 'shields': 'щити', 'tools': 'інструменти',
     'items': 'предмети', 'armor': 'броня', 'weapons': 'зброя'}
X, Y = '(' + '|'.join(M) + ')', '(' + '|'.join(T) + ')'
D = ' Множиться на модифікатор складності чанка.'
ORD = ' Порядок частин: чоботи, поножі, нагрудник, шолом.'
R = [(rf'The chance that mobs can spawn with {X} {Y}\.', 'Шанс, що моби з\'являтимуться з таким спорядженням: {t} ({m}).'),
     (rf'The chance that if a mob spawns with {X} armor that they will be enchanted\. This .*', 'Шанс, що броня моба буде зачарована ({m}).' + D),
     (rf'The chance that if a mob spawns with {X} weapons that it will be enchanted\. This .*', 'Шанс, що зброя моба буде зачарована ({m}).' + D + ' Потрібно ввімкнути canSpawnWeapon.'),
     (rf'The chance on hard mode that after each piece of {X} armor .*', 'Шанс на важкій складності, що після кожної частини броні ({m}) моб більше частин не отримає.' + ORD),
     (rf'The chance that after each piece of {X} armor .*', 'Шанс, що після кожної частини броні ({m}) моб більше частин не отримає.' + ORD),
     (rf'If enabled, zombies can spawn with {X} weapons\.', 'Якщо ввімкнено, зомбі можуть з\'являтися зі зброєю ({m}).'),
     (rf'The chance that mobs will spawn with {X} swords rather than .*', 'Шанс, що моби з\'являться з мечами, а не з лопатами ({m}). Потрібно ввімкнути canSpawnWeapon.'),
     (rf'Spawn chances for pieces of {X} gear\. Note.*', 'Шанси появи частин спорядження ({m}). Примітка: ці значення діють після перевірки загального mobArmorSpawnRate (або відповідного шансу зброї) і рівного поділу між матеріалами.'),
     (rf'Protection value of {X} {Y}\.', 'Захист: {t} ({m}).'),
     (rf'Attack speed of {X} {Y}\.', 'Швидкість атаки: {t} ({m}).'),
     (rf'Attack damage modifier of {X} {Y}\.', 'Модифікатор шкоди: {t} ({m}).'),
     (rf'Attack damage modifier of {X} {Y}\. Must be greater .*', 'Модифікатор шкоди: {t} ({m}). Має бути не менший за від\'ємну базову шкоду.'),
     (rf'Attack damage modifier of {X} {Y}\. Must be less .*', 'Модифікатор шкоди: {t} ({m}). Має бути не більший за базову шкоду.'),
     (rf'Base attack damage of {X} items\.', 'Базова шкода предметів ({m}).'),
     (rf'Maximum durability of {X} {Y}\.', 'Найбільша міцність: {t} ({m}).'),
     (rf'Efficiency of {X} {Y}\.', 'Ефективність: {t} ({m}).'),
     (rf'Natural enchantability factor of {X} {Y}\.', 'Природна зачаровуваність: {t} ({m}).'),
     (rf'Base armor knockback resistance value of {X} armor\.', 'Базовий опір відкиданню броні ({m}).'),
     (rf'Base armor toughness value of {X} armor\.', 'Базова твердість броні ({m}).'),
     (rf'Edit {X} Settings', 'Змінити налаштування ({m})'), (rf'Material Settings for {X}', 'Налаштування матеріалу: {m}'),
     (rf'{X} Gear', 'Спорядження ({m})')]
out = []
for e, i in ids.items():
    for p, u in R:
        m = re.fullmatch(p, e)
        if m:
            g = m.groups(); out.append(f'{i}\t' + u.format(m=M[g[0]], t=T[g[1]].capitalize() if len(g) > 1 and u.index('{t}') == 0 else T[g[1]] if len(g) > 1 else '')); break
open(W + '/t_mektools.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n'); print('mektools:', len(out))
