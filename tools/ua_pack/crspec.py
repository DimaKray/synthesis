"""Spectrum: шаблонні назви блоків (родини матеріалів, голови мобів, ідоли, кристали). Пише crwork/t_spec.txt."""
import json, os, re
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crwork')
D = {}
def fam(en, gen, parts, plural=None):
    for p, uk in parts.items(): D[f'{en} {p}'.strip()] = uk.replace('@', gen)
ST = {'Slab': 'Плита з @', 'Stairs': 'Сходи з @', 'Wall': 'Стіна з @', 'Pillar': 'Колона з @', 'Bricks': 'Цегла з @',
      'Brick Slab': 'Плита з цегли з @', 'Brick Stairs': 'Сходи з цегли з @', 'Brick Wall': 'Стіна з цегли з @',
      'Tiles': 'Кахлі з @', 'Tile Slab': 'Плита з кахлів з @', 'Tile Stairs': 'Сходи з кахлів з @', 'Tile Wall': 'Стіна з кахлів з @',
      'Tiles Slab': 'Плита з кахлів з @', 'Tiles Stairs': 'Сходи з кахлів з @', 'Tiles Wall': 'Стіна з кахлів з @',
      'Shingles': 'Ґонт з @', 'Button': 'Кнопка з @', 'Pressure Plate': 'Натискна плита з @'}
WD = {**ST, 'Planks': 'Дошки з @', 'Door': 'Двері з @', 'Trapdoor': 'Люк з @', 'Fence': 'Паркан з @', 'Fence Gate': 'Хвіртка з @',
      'Lantern': 'Ліхтар з @', 'Lamp': 'Лампа з @', 'Light': 'Світильник з @', 'Amphora': 'Амфора з @', 'Barrel': 'Діжка з @',
      'Leaves': 'Листя @', 'Log': 'Колода @', 'Wood': 'Деревина @', 'Roots': 'Коріння @'}
for en, nom, gen in [('Basal Marble', 'Базальний мармур', 'базального мармуру'), ('Blackslag', 'Чорний шлак', 'чорного шлаку'),
        ('Bone Ash', 'Кістяний попіл', 'кістяного попелу'), ('Shale Clay', 'Сланцева глина', 'сланцевої глини')]:
    fam(en, gen, ST); D[en] = nom
    for a, m, f, gm, gf in [('Polished', 'Полірований', 'Полірована', 'полірованого', 'полірованої'), ('Exposed', '', 'Вивітрена', '', 'вивітреної'),
            ('Weathered', '', 'Обвітрена', '', 'обвітреної'), ('Exposed Polished', '', 'Вивітрена полірована', '', 'вивітреної полірованої'),
            ('Weathered Polished', '', 'Обвітрена полірована', '', 'обвітреної полірованої'), ('Tilled', '', 'Зорана', '', ''), ('Cobbled', '', '', '', '')]:
        fe = nom.endswith('а')
        D[f'{a} {en}'] = f'{f if fe else m} {nom.lower()}'
        fam(f'{a} {en}', f'{gf if fe else gm} {gen}', ST)
D['Cobbled Blackslag'] = 'Кругляк чорного шлаку'
fam('Cobbled Blackslag', 'кругляка чорного шлаку', ST)
fam('Pyrite', 'піриту', ST); fam('Calcite', 'кальциту', {k: v for k, v in ST.items() if 'Tile' in k}); fam('Smooth Basalt', 'гладкого базальту', ST)
fam('Preservation', 'каменю збереження', ST)
for en, g, a, col in [('Chestnut', 'каштанового', 'Каштанов', 'ий'), ('Ebony', 'ебенового', 'Ебенов', 'ий'), ('Ivory', 'кремового', 'Кремов', 'ий'), ('Slate', 'сірого', 'Сір', 'ий')]:
    fam(f'{en} Noxwood', f'{g} чорнодерева', WD)
    D[f'{en} Noxshroom'] = f'{a}ий чорногриб'; D[f'Potted {en} Noxshroom'] = f'{a}ий чорногриб у горщику'
    for p, uk in {'Block': 'Блок шапки', 'Gills': 'Пластинки', 'Hyphae': 'Гіфи', 'Stem': 'Ніжка'}.items():
        D[f'{en} Noxcap {p}'] = f'{uk} {g} чорногриба'
    D[f'Stripped {en} Noxcap Hyphae'] = f'Обтесані гіфи {g} чорногриба'; D[f'Stripped {en} Noxcap Stem'] = f'Обтесана ніжка {g} чорногриба'
fam('Weeping Gala', 'плакучої гали', WD); fam('Spirit Sallow', 'духової верби', WD)
D['Stripped Weeping Gala Log'] = 'Обтесана колода плакучої гали'; D['Stripped Weeping Gala Wood'] = 'Обтесана деревина плакучої гали'
# самоцвіти
for en, a, g, i in [('Amethyst', 'аметист', 'аметисту', 'аметистом'), ('Citrine', 'цитрин', 'цитрину', 'цитрином'), ('Topaz', 'топаз', 'топазу', 'топазом'),
        ('Onyx', 'онікс', 'оніксу', 'оніксом'), ('Moonstone', 'місячний камінь', 'місячного каменю', 'місячним каменем')]:
    D.update({f'{en} Basalt Light': f'Базальтовий світильник з {i}', f'{en} Calcite Light': f'Кальцитовий світильник з {i}',
              f'{en} Chiseled Basalt': f'Різьблений базальт з {i}', f'{en} Chiseled Calcite': f'Різьблений кальцит з {i}',
              f'Block of {en} Powder': f'Блок порошку {g}', f'Polished {en}': f'Полірований {a}', f'{en} Bricks': f'Цегла з {g}',
              f'{en} Pylon': f'Пілон з {g}', f'Budding {en}': f'Брунькуючий {a}', f'Deepslate {en} Ore': f'Глибосланцева руда {g}',
              f'{en} Ore': f'Руда {g}', f'Blackslag {en} Ore': f'Руда {g} в чорному шлаку', f'{en} Glass': f'Скло з {g}', f'{en} Glass Pane': f'Шибка з {g}'})
D['Moonstone Chime'] = 'Дзвіночок з місячного каменю'; D['Block of Moonstone'] = 'Блок місячного каменю'; D['Semi-Permeable Moonstone Glass'] = 'Напівпроникне скло з місячного каменю'
G = {'Azurite': 'азуриту', 'Malachite': 'малахіту', 'Bloodstone': 'кривавика', 'Bismuth': 'вісмуту', 'Coal': 'вугілля', 'Echo': 'відлуння', 'Fluix Crystal': 'флюїксового кристала',
     'Globette': 'ґобера', 'End Globette': 'ґобера Енду', 'Nether Globette': 'ґобера Незеру', 'End Gobber': 'ґобера Енду', 'Nether Gobber': 'ґобера Незеру', 'Glowstone': 'світлокаменю',
     'Netherite Scrap': 'незеритового брухту', 'Redstone': 'редстоуну', 'Certus Quartz': 'істинного кварцу', 'Moonstone': 'місячного каменю', 'Citrine': 'цитрину',
     'Topaz': 'топазу', 'Onyx': 'оніксу', 'Shimmerstone': 'мерехтокаменю', 'Stratine': 'стратину', 'Paltaeria': 'палтерії'}
for en, g in G.items():
    for s, u in (('Small', 'Малий'), ('Medium', 'Середній'), ('Large', 'Великий')): D[f'{s} {en} Bud'] = f'{u} бутон {g}'
    D.update({f'{en} Cluster': f'Скупчення {g}', f'Block of Pure {en}': f'Блок чистого {g}', f'Block of Raw {en}': f'Блок необробленого {g}'})
    for p, u in (('', 'Руда {}'), ('Blackslag ', 'Руда {} в чорному шлаку'), ('Deepslate ', 'Глибосланцева руда {}')): D.setdefault(f'{p}{en} Ore', u.format(g))
D['Block of Pure Coal'] = 'Блок чистого вугілля'; D['Azurite Bricks'] = 'Азуритова цегла'; D['Malachite Bricks'] = 'Малахітова цегла'
# голови
H = {'Allay': 'збирика', 'Armadillo': 'броненосця', 'Breeze': 'вітреня', 'Bogged': 'болотника', 'Marrow': 'мозковика', 'Splinterspawn': 'скалкороду', 'Blue Axolotl': 'синього аксолотля',
 'Cyan Axolotl': 'бірюзового аксолотля', 'Gold Axolotl': 'золотого аксолотля', 'Leucistic Axolotl': 'білого аксолотля', 'Wild Axolotl': 'дикого аксолотля', 'Bat': 'кажана', 'Bee': 'бджоли',
 'Blaze': 'пломеня', 'Camel': 'верблюда', 'Cat': 'кота', 'Cave Spider': 'печерного павука', 'Chicken': 'курки', 'Cod': 'тріски', 'Cow': 'корови', 'Dolphin': 'дельфіна', 'Donkey': 'віслюка',
 'Drowned': 'потопельника', 'Egg Laying Wooly Pig': 'яйценосної вовняної свині', 'Elder Guardian': 'стародавнього вартового', 'Endermite': 'ендермайта', 'Evoker': 'заклинача', 'Arctic Fox': 'полярної лисиці',
 'Fox': 'лисиці', 'Cold Frog': 'холодної жаби', 'Temperate Frog': 'помірної жаби', 'Warm Frog': 'теплої жаби', 'Ghast': 'ґаста', 'Glow Squid': 'сяйного кальмара', 'Goat': 'кози', 'Guardian': 'вартового',
 'Hoglin': 'гоґліна', 'Horse': 'коня', 'Husk': 'висушня', 'Illusioner': 'ілюзіоніста', 'Iron Golem': 'залізного голема', 'Kindling': 'кіндлінга', 'Llama': 'лами', 'Magma Cube': 'магмового куба',
 'Monstrosity': 'Страховиська', 'Brown Mooshroom': 'коричневого мушрума', 'Red Mooshroom': 'червоного мушрума', 'Mule': 'мула', 'Ocelot': 'оцелота', 'Panda': 'панди', 'Phantom': 'фантома', 'Pig': 'свині',
 'Pillager': 'грабіжника', 'Polar Bear': 'білого ведмедя', 'Pufferfish': 'скелезуба', 'Rabbit': 'кролика', 'Piglin Brute': 'дикого піґліна', 'Ravager': 'спустошувача', 'Salmon': 'лосося', 'Sheep': 'вівці',
 'Shulker': 'шалкера', 'Silverfish': 'лусківниці', 'Slime': 'слимака', 'Sniffer': 'нюхача', 'Snow Golem': 'снігового голема', 'Squid': 'кальмара', 'Stray': 'блукача', 'Strider': 'страйдера', 'Tadpole': 'пуголовка',
 'Tropical Fish': 'тропічної риби', 'Turtle': 'черепахи', 'Vex': 'бісика', 'Villager': 'жителя', 'Vindicator': 'поборника', 'Wandering Trader': 'крамаря', 'Warden': 'Боронителя', 'Witch': 'відьми', 'Wolf': 'вовка',
 'Zoglin': 'зоґліна', 'Zombie Horse': 'коня-зомбі', 'Zombie Villager': 'зомбі-жителя', 'Zombified Piglin': 'зомбованого піґліна'}
for k, v in H.items(): D[k + ' Head'] = 'Голова ' + v
D['Skeleton Horse Skull'] = 'Череп коня-скелета'
I = dict(x.split('=') for x in """Covert=Потайний|Swift=Прудкий|Diligent=Старанний|Vitriolic=Уїдливий|Wayward=Норовливий|Conceited=Пихатий|Peaceful=Мирний|Creeping=Скрадливий|Mighty=Могутній|Otherworldly=Потойбічний|Jagged=Зубчастий|Zealotic=Фанатичний|Social=Товариський|Cunning=Хитрий|Spooky=Моторошний|Gleaming=Блискучий|Stubborn=Упертий|Protective=Захисний|Graceful=Граційний|Deceiving=Оманливий|Prideful=Гордовитий|Studious=Допитливий|Haunting=Примарний|Prudent=Розважливий|Enraged=Розлючений|Bellicose=Войовничий|Inconspicuous=Непримітний|Cheeky=Зухвалий|Devout=Побожний|Reclusive=Відлюдькуватий|Nimble=Спритний|Derelict=Занедбаний|Bouncy=Стрибучий|Adjuvant=Помічний|Lurking=Причаєний|Clumsy=Незграбний|Forgotten=Забутий|Hot-tempered=Запальний|Tenacious=Чіпкий|Auguring=Віщий|Destructive=Руйнівний|Occult=Окультний|Faithful=Вірний""".split('|'))
for k, v in I.items(): D[k + ' Idol'] = v + ' ідол'
ids = json.load(open(W + '/ids.json', encoding='utf-8')); n = 0
it = ids.items() if isinstance(ids, dict) else enumerate(ids)
with open(W + '/t_spec.txt', 'w', encoding='utf-8', newline='\n') as f:
    for a, b in it:
        en, i = (a, b) if not str(a).isdigit() else (b, a)
        if isinstance(en, str) and en in D: f.write(f'{i}\t{D[en]}\n'); n += 1
print('Spectrum за шаблонами:', n)
