"""Збирає клієнтську FTB Continuum 2 для друзів (лише для своїх — збірка FTB, публічно не викладати):
  Continuum2-Prism.zip       — Prism Launcher (Add Instance → Import)
  Continuum2-CurseForge.zip  — CurseForge (Create Custom Profile → Import)
  Continuum2-AllInOne.zip    — TLauncher та інші: розпакувати в .minecraft (з NeoForge)
Джерело: C:/Users/dimak/Continuum2/client — файли, завантажені за маніфестом API FTB
(ftbdl.py <manifest> <тека> client), NeoForge-клієнт у C:/Users/dimak/Continuum2/nf.
options.txt не кладемо: збірка сама ставить свої налаштування з configureddefaults при першому запуску.
Український ресурспак Continuum_UA (tools/ua_pack/c2_build.py) береться з профілю CurseForge і вмикається
в configureddefaults/options.txt.
Запуск: python tools/make_continuum_pack.py"""
import json, os, struct, zipfile

ROOT = r"C:/Users/dimak/Continuum2"
SRC = ROOT + "/client"
NF = ROOT + "/nf"
UA = r"C:/Users/dimak/curseforge/minecraft/Instances/Continuum 2/resourcepacks/Continuum_UA"
OPTS = 'configureddefaults/options.txt'
OUT = r"C:/Users/dimak/Downloads/Continuum2-pack"
SERVER_IP = "87.76.218.216"
MC, NEOFORGE, VERSION, NAME = "1.21.1", "21.1.268", "1.2.0", "FTB Continuum 2"


def nbt_string(s):
    b = s.encode('utf-8')
    return struct.pack('>H', len(b)) + b


def servers_dat():
    srv = (b'\x08' + nbt_string('name') + nbt_string('Continuum 2 (Capitalism)')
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
            if rel in ('default-server.properties', OPTS):
                continue
            out.append((rel, full))
    for root, _, names in os.walk(UA):
        for n in names:
            full = os.path.join(root, n)
            out.append(('resourcepacks/Continuum_UA/' + os.path.relpath(full, UA).replace('\\', '/'), full))
    return sorted(out)


def options():
    """configureddefaults/options.txt з увімкненим Continuum_UA (останнім — найвищий пріоритет)."""
    lines = open(os.path.join(SRC, OPTS), encoding='utf-8').read().splitlines()
    for i, l in enumerate(lines):
        if l.startswith('resourcePacks:') and 'Continuum_UA' not in l:
            lines[i] = l[:-1] + ',"file/Continuum_UA"]'
    return '\n'.join(lines) + '\n'


def write_zip(path, prefix, extra, more=()):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, data in extra.items():
            z.writestr(name, data)
        for rel, full in list(files()) + list(more):
            ct = zipfile.ZIP_STORED if rel.endswith(('.jar', '.zip')) else zipfile.ZIP_DEFLATED
            z.write(full, (prefix + rel) if not rel.startswith(('versions/', 'libraries/')) else rel, compress_type=ct)


def main():
    os.makedirs(OUT, exist_ok=True)
    common = {'servers.dat': servers_dat(), OPTS: options()}
    mmc = {'formatVersion': 1, 'components': [
        {'uid': 'net.minecraft', 'version': MC, 'important': True},
        {'uid': 'net.neoforged', 'version': NEOFORGE}]}
    cfg = (f'InstanceType=OneSix\nname={NAME}\niconKey=default\n'
           'OverrideMemory=true\nMinMemAlloc=4096\nMaxMemAlloc=8192\n')
    prism = {'mmc-pack.json': json.dumps(mmc, indent=2), 'instance.cfg': cfg}
    prism.update({'.minecraft/' + k: v for k, v in common.items()})
    p1 = os.path.join(OUT, 'Continuum2-Prism.zip')
    write_zip(p1, '.minecraft/', prism)

    manifest = {'minecraft': {'version': MC, 'modLoaders': [{'id': f'neoforge-{NEOFORGE}', 'primary': True}],
                              'recommendedRam': 8192},
                'manifestType': 'minecraftModpack', 'manifestVersion': 1,
                'name': NAME, 'version': VERSION, 'author': 'FTB', 'files': [], 'overrides': 'overrides'}
    cf = {'manifest.json': json.dumps(manifest, indent=2)}
    cf.update({'overrides/' + k: v for k, v in common.items()})
    p2 = os.path.join(OUT, 'Continuum2-CurseForge.zip')
    write_zip(p2, 'overrides/', cf)

    more = []
    for top in ('versions', 'libraries'):
        for root, _, names in os.walk(os.path.join(NF, top)):
            for n in names:
                full = os.path.join(root, n)
                more.append((os.path.relpath(full, NF).replace('\\', '/'), full))
    p3 = os.path.join(OUT, 'Continuum2-AllInOne.zip')
    write_zip(p3, '', dict(common), more)
    for p in (p1, p2, p3):
        print(f'{os.path.basename(p)}: {os.path.getsize(p) / 2**20:.0f} МБ')


if __name__ == '__main__':
    main()
