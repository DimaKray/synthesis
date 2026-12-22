"""Збирає клієнтську Craftoria для друзів (лише для своїх, публічно не викладати):
  Craftoria-Prism.zip       — Prism Launcher (Add Instance → Import), усі моди всередині
  Craftoria-CurseForge.zip  — CurseForge (Create Custom Profile → Import): оригінальний маніфест,
                              CurseForge сам докачає моди; + servers.dat з нашим сервером
  Craftoria-AllInOne.zip    — TLauncher та інші: розпакувати в .minecraft (з NeoForge)
Джерело: C:/Users/dimak/Craftoria/client — `cfdl.py dl/Craftoria-<версія>.zip client` (усі моди, і клієнтські),
NeoForge-клієнт у C:/Users/dimak/Craftoria/nf (`java -jar neoforge-<v>-installer.jar --install-client nf`).
Запуск: python tools/make_craftoria_pack.py"""
import json, os, struct, zipfile

ROOT = r"C:/Users/dimak/Craftoria"
SRC = ROOT + "/client"
NF = ROOT + "/nf"
PACK = ROOT + "/dl/Craftoria-1.37.0.zip"
OUT = r"C:/Users/dimak/Downloads/Craftoria-pack"
SERVER_IP = "87.76.218.216"
CF_NEOFORGE = "21.1.268"  # для CurseForge-архіву (у його каталозі немає 21.1.249)
QL = 'config/ftbquests/quests/lang/'  # переклад квестів (tools/ua_pack/craftoria/cq.py build → SRC/QL)
QUEST_LANGS = ('uk_ua.snbt', 'ru_ru.snbt')
# ресурспак з перекладом модів (tools/ua_pack/cr_build.py); у всіх архівах увімкнений через options.txt
UA = r"C:/Users/dimak/curseforge/minecraft/Instances/Craftoria/resourcepacks/Craftoria_UA"
DEFAULTS = SRC + '/kubejs/config/defaultoptions.txt'  # типові налаштування самої збірки


def nbt_string(s):
    b = s.encode('utf-8')
    return struct.pack('>H', len(b)) + b


def servers_dat():
    srv = (b'\x08' + nbt_string('name') + nbt_string('Craftoria (наш сервер)')
           + b'\x08' + nbt_string('ip') + nbt_string(SERVER_IP)
           + b'\x01' + nbt_string('acceptTextures') + b'\x01' + b'\x00')
    lst = b'\x09' + nbt_string('servers') + b'\x0a' + struct.pack('>i', 1) + srv
    return b'\x0a' + nbt_string('') + lst + b'\x00'


def files():
    out = []
    for root, _, names in os.walk(SRC):
        for n in names:
            full = os.path.join(root, n)
            rel = os.path.relpath(full, SRC).replace('\\', '/')
            if rel in ('manifest.json', 'servers.dat'):
                continue
            out.append((rel, full))
    return sorted(out + ua_files())


def options():
    """Типові налаштування збірки + українська мова (пак має лише uk_ua) + увімкнений Craftoria_UA."""
    skip = ('version:', 'lang:', 'resourcePacks:', 'incompatibleResourcePacks:')
    keep = [l for l in open(DEFAULTS, encoding='utf-8').read().splitlines() if l and not l.startswith(skip)]
    return '\n'.join(['version:3955', 'lang:uk_ua', *keep,
                      'resourcePacks:["vanilla","mod_resources","file/Craftoria_UA"]',
                      'incompatibleResourcePacks:[]']) + '\n'


def ua_files(prefix='resourcepacks/Craftoria_UA/'):
    return [(prefix + os.path.relpath(os.path.join(root, n), UA).replace('\\', '/'), os.path.join(root, n))
            for root, _, names in os.walk(UA) for n in names]


def write_zip(path, prefix, extra, more=()):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, data in extra.items():
            z.writestr(name, data)
        for rel, full in list(files()) + list(more):
            ct = zipfile.ZIP_STORED if rel.endswith(('.jar', '.zip')) else zipfile.ZIP_DEFLATED
            z.write(full, (prefix + rel) if not rel.startswith(('versions/', 'libraries/')) else rel, compress_type=ct)


def main():
    os.makedirs(OUT, exist_ok=True)
    man = json.load(open(os.path.join(SRC, 'manifest.json'), encoding='utf-8'))
    mc = man['minecraft']['version']
    nf = man['minecraft']['modLoaders'][0]['id'].split('-', 1)[1]
    name = f"{man.get('name', 'Craftoria')} {man.get('version', '')}".strip()

    mmc = {'formatVersion': 1, 'components': [
        {'uid': 'net.minecraft', 'version': mc, 'important': True},
        {'uid': 'net.neoforged', 'version': nf}]}
    cfg = (f'InstanceType=OneSix\nname={name}\niconKey=default\n'
           'OverrideMemory=true\nMinMemAlloc=4096\nMaxMemAlloc=8192\n')
    prism = {'mmc-pack.json': json.dumps(mmc, indent=2), 'instance.cfg': cfg,
             '.minecraft/servers.dat': servers_dat(), '.minecraft/options.txt': options()}
    p1 = os.path.join(OUT, 'Craftoria-Prism.zip')
    write_zip(p1, '.minecraft/', prism)

    # CurseForge: оригінальний архів збірки + наш servers.dat
    p2 = os.path.join(OUT, 'Craftoria-CurseForge.zip')
    ov = man.get('overrides', 'overrides') + '/'
    with zipfile.ZipFile(PACK) as src, zipfile.ZipFile(p2, 'w', zipfile.ZIP_DEFLATED) as z:
        for it in src.infolist():
            if it.filename == 'manifest.json':
                # CurseForge не має інсталятора neoforge-21.1.249 («No download URL found») — беремо новіший
                m = json.loads(src.read(it.filename))
                m['minecraft']['modLoaders'] = [{'id': f'neoforge-{CF_NEOFORGE}', 'primary': True}]
                z.writestr(it, json.dumps(m, indent=2))
            elif it.filename != ov + 'servers.dat':
                z.writestr(it, src.read(it.filename))
        z.writestr(ov + 'servers.dat', servers_dat())
        z.writestr(ov + 'options.txt', options())
        for rel, full in ua_files(ov + 'resourcepacks/Craftoria_UA/'):
            z.write(full, rel)
        for n in QUEST_LANGS:
            z.write(os.path.join(SRC, QL + n), ov + QL + n)

    more = []
    for top in ('versions', 'libraries'):
        for root, _, names in os.walk(os.path.join(NF, top)):
            for n in names:
                full = os.path.join(root, n)
                more.append((os.path.relpath(full, NF).replace('\\', '/'), full))
    p3 = os.path.join(OUT, 'Craftoria-AllInOne.zip')
    write_zip(p3, '', {'servers.dat': servers_dat(), 'options.txt': options()}, more)
    # окремо сам переклад — для тих, хто збірку вже поставив (покласти в resourcepacks)
    p4 = os.path.join(OUT, 'Craftoria_UA.zip')
    with zipfile.ZipFile(p4, 'w', zipfile.ZIP_DEFLATED) as z:
        for rel, full in ua_files(''):
            z.write(full, rel)
    for p in (p1, p2, p3, p4):
        print(f'{os.path.basename(p)}: {os.path.getsize(p) / 2**20:.0f} МБ')


if __name__ == '__main__':
    main()
