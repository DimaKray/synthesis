#!/usr/bin/env python3
"""Збирає збірку CurseForge за її zip-архівом (manifest.json + overrides) без API-ключа.

  python3 cfdl.py <pack.zip> <тека> [--ignore 123,456] [--server-setup server-setup-config.yaml]

Моди качаються через https://www.curseforge.com/api/v1/mods/<p>/files/<f>/download
(перенаправляє на mediafilez.forgecdn.net). --server-setup бере список ignoreProject
(клієнтські моди) з server-setup-config.yaml серверного паку.
"""
import concurrent.futures as cf
import json, os, re, sys, shutil, time, urllib.request, zipfile

UA = {"User-Agent": "Mozilla/5.0"}


def fetch(url, dest, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                final = r.geturl()
                data = r.read()
            name = urllib.request.unquote(final.rsplit("/", 1)[-1])
            return name, data
        except Exception as e:  # noqa
            err = e
            time.sleep(2 + i * 3)
    raise RuntimeError(f"{url}: {err}")


def main():
    a = sys.argv[1:]
    pack, out = a[0], a[1]
    ignore = set()
    if "--ignore" in a:
        ignore |= {int(x) for x in a[a.index("--ignore") + 1].split(",") if x}
    if "--server-setup" in a:
        txt = open(a[a.index("--server-setup") + 1], encoding="utf-8").read()
        block = txt.split("ignoreProject:", 1)[1].split("installPath", 1)[0]
        ignore |= {int(m) for m in re.findall(r"^\s*-\s*(\d+)", block, re.M)}
    z = zipfile.ZipFile(pack)
    man = json.loads(z.read("manifest.json"))
    ov = man.get("overrides", "overrides") + "/"
    os.makedirs(os.path.join(out, "mods"), exist_ok=True)
    for n in z.namelist():
        if n.startswith(ov) and not n.endswith("/"):
            dst = os.path.join(out, n[len(ov):])
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as f:
                f.write(z.read(n))
    files = [f for f in man["files"] if f["projectID"] not in ignore]
    print("loader:", man["minecraft"]["modLoaders"], "files:", len(files), "ignored:", len(man["files"]) - len(files))

    def job(f):
        url = f"https://www.curseforge.com/api/v1/mods/{f['projectID']}/files/{f['fileID']}/download"
        name, data = fetch(url, None)
        sub = "mods"
        if name.endswith(".zip"):
            import io
            names = zipfile.ZipFile(io.BytesIO(data)).namelist()
            sub = "shaderpacks" if any(n.startswith("shaders/") for n in names) else "resourcepacks"
        os.makedirs(os.path.join(out, sub), exist_ok=True)
        with open(os.path.join(out, sub, name), "wb") as fh:
            fh.write(data)
        return name

    bad = []
    with cf.ThreadPoolExecutor(8) as ex:
        futs = {ex.submit(job, f): f for f in files}
        for i, fu in enumerate(cf.as_completed(futs), 1):
            try:
                fu.result()
            except Exception as e:
                bad.append((futs[fu], str(e)))
            if i % 50 == 0:
                print(i, "/", len(files), flush=True)
    print("done, failed:", len(bad))
    for f, e in bad:
        print("FAIL", f["projectID"], f["fileID"], e)
    json.dump(man, open(os.path.join(out, "manifest.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
