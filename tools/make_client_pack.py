"""Збирає клієнтську збірку Capitalism для друзів у двох форматах:
  Capitalism-Prism.zip       — імпорт у Prism Launcher (Add Instance → Import)
  Capitalism-CurseForge.zip  — імпорт у CurseForge (Create Custom Profile → Import)
Беремо моди/конфіги/KubeJS/ресурспак з профілю CurseForge Дмитра, без серверного DirectAuth.
Додаємо servers.dat з сервером і options.txt з увімкненим українським ресурспаком.
Запуск: python tools/make_client_pack.py [вихідна_тека]"""
import io, json, os, struct, sys, zipfile

SRC = r"C:/Users/dimak/curseforge/minecraft/Instances/Capitalism"
OUT = sys.argv[1] if len(sys.argv) > 1 else r"C:/Users/dimak/Downloads/Capitalism-pack"
SERVER_IP = "87.76.218.216"
MC, NEOFORGE = "1.21.1", "21.1.267"
VERSION = "1.0"
SKIP_MODS = ('directauth',)                      # лише для сервера
SKIP_PARTS = ('kubejs/exported', '.bak', 'kubejs/server_scripts/capitalism_dump.js',
              'config/inventoryprofilesnext/87.')   # особисті налаштування слотів Дмитра на сервері
# Конфіги, які у друзів мають бути іншими, ніж у профілі Дмитра (кладуться замість файлу з профілю)
CONFIG_OVERRIDES = {
    # Inventory Profiles Next: без фіолетових стрілок автопоповнення над хотбаром
    'config/inventoryprofilesnext/inventoryprofiles.json': json.dumps({
        'ModSettings': {'first_run': False},
        'AutoRefillSettings': {'auto_refill_enable_horbar_indicator_icons': False},
    }, indent=4),
}


def nbt_string(s):
    b = s.encode('utf-8')
    return struct.pack('>H', len(b)) + b


def servers_dat():
    """Нестиснений NBT: {servers: [{name, ip, acceptTextures}]}."""
    srv = (b'\x08' + nbt_string('name') + nbt_string('Capitalism')
           + b'\x08' + nbt_string('ip') + nbt_string(SERVER_IP)
           + b'\x01' + nbt_string('acceptTextures') + b'\x01'
           + b'\x00')
    lst = b'\x09' + nbt_string('servers') + b'\x0a' + struct.pack('>i', 1) + srv
    return b'\x0a' + nbt_string('') + lst + b'\x00'


OPTIONS = ('resourcePacks:["vanilla","mod_resources","file/Capitalism_UA"]\n'
           'incompatibleResourcePacks:[]\n'
           'lang:ru_ru\n')


def files():
    """(шлях у збірці, абсолютний шлях) для всього, що йде гравцю."""
    out = []
    for f in sorted(os.listdir(os.path.join(SRC, 'mods'))):
        if f.endswith('.jar') and not f.lower().startswith(SKIP_MODS):
            out.append(('mods/' + f, os.path.join(SRC, 'mods', f)))
    for top in ('config', 'kubejs', 'resourcepacks/Capitalism_UA', 'shaderpacks', 'patchouli_books'):
        base = os.path.join(SRC, top)
        if not os.path.exists(base):
            continue
        for root, _, names in os.walk(base):
            for n in names:
                full = os.path.join(root, n)
                rel = os.path.relpath(full, SRC).replace('\\', '/')
                if any(p in rel for p in SKIP_PARTS) or rel in CONFIG_OVERRIDES:
                    continue
                out.append((rel, full))
    return out


def write_zip(path, prefix, extra):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, data in extra.items():
            z.writestr(name, data)
        for rel, full in files():
            # jar-и вже стиснені — кладемо без повторного стиснення
            ct = zipfile.ZIP_STORED if rel.endswith(('.jar', '.zip')) else zipfile.ZIP_DEFLATED
            z.write(full, prefix + rel, compress_type=ct)


def main():
    os.makedirs(OUT, exist_ok=True)
    common = {'servers.dat': servers_dat(), 'options.txt': OPTIONS, **CONFIG_OVERRIDES}

    # Prism Launcher: instance.cfg + mmc-pack.json + .minecraft/
    mmc = {'formatVersion': 1, 'components': [
        {'uid': 'net.minecraft', 'version': MC, 'important': True},
        {'uid': 'net.neoforged', 'version': NEOFORGE}]}
    cfg = ('InstanceType=OneSix\nname=Capitalism\niconKey=default\n'
           'OverrideMemory=true\nMinMemAlloc=4096\nMaxMemAlloc=8192\n')
    prism_extra = {'mmc-pack.json': json.dumps(mmc, indent=2), 'instance.cfg': cfg}
    prism_extra.update({'.minecraft/' + k: v for k, v in common.items()})
    p1 = os.path.join(OUT, 'Capitalism-Prism.zip')
    write_zip(p1, '.minecraft/', prism_extra)

    # CurseForge: manifest.json + overrides/ (усі моди лежать в overrides, без завантаження з CF)
    manifest = {'minecraft': {'version': MC, 'modLoaders': [{'id': f'neoforge-{NEOFORGE}', 'primary': True}],
                              'recommendedRam': 8192},
                'manifestType': 'minecraftModpack', 'manifestVersion': 1,
                'name': 'Capitalism', 'version': VERSION, 'author': 'DimaKray', 'files': [], 'overrides': 'overrides'}
    cf_extra = {'manifest.json': json.dumps(manifest, indent=2, ensure_ascii=False)}
    cf_extra.update({'overrides/' + k: v for k, v in common.items()})
    p2 = os.path.join(OUT, 'Capitalism-CurseForge.zip')
    write_zip(p2, 'overrides/', cf_extra)

    outs = [p1, p2]
    # «Все в одному» для лаунчерів без NeoForge у списку (TLauncher тощо): розпакувати в .minecraft.
    # NF_CLIENT — тека, куди офіційний інсталятор поставив клієнт (java -jar installer.jar --install-client <тека>).
    nf = os.environ.get('NF_CLIENT')
    if nf and os.path.isdir(os.path.join(nf, 'versions')):
        p3 = os.path.join(OUT, 'Capitalism-AllInOne.zip')
        write_zip(p3, '', dict(common))
        with zipfile.ZipFile(p3, 'a', zipfile.ZIP_DEFLATED) as z:
            for top in ('versions', 'libraries'):
                for root, _, names in os.walk(os.path.join(nf, top)):
                    for n in names:
                        full = os.path.join(root, n)
                        rel = os.path.relpath(full, nf).replace('\\', '/')
                        ct = zipfile.ZIP_STORED if rel.endswith(('.jar', '.zip')) else zipfile.ZIP_DEFLATED
                        z.write(full, rel, compress_type=ct)
        outs.append(p3)

    n = len(files())
    for p in outs:
        print(f'{os.path.basename(p)}: {os.path.getsize(p) / 2**20:.0f} МБ, файлів {n + 2}')


if __name__ == '__main__':
    main()
