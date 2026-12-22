"""Craftoria: Create Casing («Zinc Encased Copper Shaft») і стиснені блоки KubeJS → crwork/t_casing.txt."""
import json, os, re
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crwork')
L = lambda n: json.load(open(os.path.join(W, n), encoding='utf-8'))
ids, reuse = L('ids.json'), L('reuse.json')
A = lambda s: dict(m=s + 'ий', f=s + 'а', n=s + 'е', p=s + 'і')
def G(s): return dict(m=s, f=s, n=s, p=s)  # незмінне означення після іменника
MAT = {'Andesite': (A('андезитов'), 'в андезитовому корпусі'), 'Brass': (A('латунн'), 'в латунному корпусі'), 'Copper': (A('мідн'), 'в мідному корпусі'),
       'Zinc': (A('цинков'), 'в цинковому корпусі'), 'Creative': (A('творч'), 'у творчому корпусі'), 'Train': (A('поїздн'), 'у корпусі поїзда'),
       'Industrial Iron': (G('з промислового заліза'), 'у корпусі з промислового заліза'), 'Weathered Iron': (G('з вивітреного заліза'), 'у корпусі з вивітреного заліза'),
       'Refined Radiance': (G('з очищеного сяйва'), 'у корпусі з очищеного сяйва'), 'Shadow Steel': (G('з тіньової сталі'), 'у корпусі з тіньової сталі')}
IT = {}
for l in """Automatic Clutch=f=автоматична муфта
Clutch=f=муфта
Cogwheel=f=шестерня
Large Cogwheel=f=велика шестерня
Configurable Gearbox=f=налаштовна коробка передач
Vertical Gearbox=f=вертикальна коробка передач
Gearbox=f=коробка передач
Gearshift=m=реверс
Adjustable Chain Gearshift=m=регульований ланцюговий реверс
Fluid Pipe=f=рідинна труба
Glass Fluid Pipe=f=скляна рідинна труба
Smart Fluid Pipe=f=розумна рідинна труба
Fluid Tank=m=рідинний бак
Fluid Valve=m=рідинний клапан
Hose Pulley=m=шланговий шків
Item Drain=m=злив предметів
Mechanical Pump=f=механічна помпа
Portable Fluid Interface=m=переносний рідинний інтерфейс
Portable Storage Interface=m=переносний інтерфейс сховища
Spout=m=наливний кран
Steam Engine=m=паровий двигун
Steam Whistle=m=паровий свисток
Valve Handle=m=вентиль
Chain Conveyor=m=ланцюговий конвеєр
Deployer=m=розгортач
Mechanical Drill=m=механічний бур
Mechanical Harvester=m=механічний комбайн
Mechanical Plough=m=механічний плуг
Mechanical Roller=m=механічний коток
Mechanical Saw=f=механічна пилка
Slicer=f=нарізка
Shaft=m=вал
Glass Shaft=m=скляний вал
MLDEG Shaft=m=вал MLDEG
Depot=n=депо
Mixer=m=механічний змішувач
Press=m=механічний прес
Casing=m=корпус
Fan=m=вентилятор
Chain Drive=f=ланцюгова передача""".split('\n'):
    a, g, u = l.split('='); IT[a] = (g, u)
def name(mat, item):
    (forms, _), (g, u) = MAT[mat], IT[item]
    return f'{u} {forms[g]}' if forms['m'] == forms['f'] else f'{forms[g]} {u}'
out = {}
MR = '|'.join(MAT)
for e in ids:
    e2 = re.sub(r'^Vertical (.+) Gearbox$', r'\1 Vertical Gearbox', e)
    m = re.fullmatch(rf'({MR}) Encased (?:({MR}) )?(.+)', e2)
    if m and m[3] in IT:
        out[e] = (name(m[2], m[3]) if m[2] else IT[m[3]][1]) + ' ' + MAT[m[1]][1]; continue
    m = re.fullmatch(rf'({MR}) (.+)', e2)
    if m and m[2] in IT: out[e] = name(m[1], m[2])
CB = dict(l.split('=') for l in """Iron=заліза
Gold=золота
Diamond=алмазів
Emerald=смарагдів
Redstone=редстоуну
Lapis=лазуриту
Quartz=кварцу
Copper=міді
Netherite=незериту
Coal=вугілля
Sand=піску
Gravel=гравію
Dirt=землі
Clay=глини
Cobblestone=кругляку
Stone=каменю
Andesite=андезиту
Diorite=діориту
Granite=граніту
Basalt=базальту
Blackstone=чорнокаменю
Netherrack=незераку
End Stone=каменю Енду
Amethyst=аметисту
Deepslate=глибосланцю
Cobbled Deepslate=колотого глибосланцю
Tuff=туфу
Obsidian=обсидіану
Glowstone=світлокаменю
Platinum=платини
Aluminum=алюмінію
Lead=свинцю
Nickel=нікелю
Silver=срібла
Tin=олова
Uranium=урану
Bronze=бронзи
Steel=сталі
Invar=інвару
Electrum=електруму
Cupronickel=мельхіору
Tungsten=вольфраму
Titanium=титану
Iridium=іридію
Antimony=стибію
Monazite=монациту
Neodymium=неодиму
Yttrium=ітрію
Sulfur=сірки
Lignite Coal=бурого вугілля
Salt=солі
Bauxite=бокситу
Coke=коксу
Plutonium=плутонію
Beryllium=берилію
Silicon=кремнію
Sodium=натрію
Stainless Steel=нержавіючої сталі
Uranium 235=урану-235
Uranium 238=урану-238
Chromium=хрому
Kanthal=канталу
Osmium=осмію
Refined Obsidian=очищеного обсидіану
Refined Glowstone=очищеного світлокаменю
Fluorite=флюориту
Charcoal=деревного вугілля
Fluix=флюїксу
Certus Quartz=істинного кварцу
Entro=ентро
Charged Redstone=зарядженого редстоуну""".split('\n'))
for e in ids:
    m = re.fullmatch(r'(\d)x Compressed (.+) Block', e)
    if m and m[2] in CB: out[e] = f'{m[1]}-кратно стиснений блок {CB[m[2]]}'
out = {e: t[0].upper() + t[1:] for e, t in out.items() if e not in reuse}
open(W + '/t_casing.txt', 'w', encoding='utf-8', newline='\n').write(''.join(f'{ids[e]}\t{t}\n' for e, t in out.items()))
print(len(out), [e for e in ids if 'Compressed' in e and 'x ' in e and e not in out and e not in reuse][:20])
