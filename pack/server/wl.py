#!/usr/bin/env python3
"""Білий список для офлайн-сервера Capitalism (UUID рахується з ніку, як у офлайн-режимі).
wl.py add <нік> [нік...]   wl.py remove <нік>   wl.py list"""
import hashlib, json, subprocess, sys, uuid

WL = '/opt/minecraft/server/whitelist.json'


def offline_uuid(name):
    h = bytearray(hashlib.md5(('OfflinePlayer:' + name).encode('utf-8')).digest())
    h[6] = (h[6] & 0x0f) | 0x30
    h[8] = (h[8] & 0x3f) | 0x80
    return str(uuid.UUID(bytes=bytes(h)))


def main():
    data = json.load(open(WL, encoding='utf-8'))
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'list'
    if cmd == 'add':
        for n in sys.argv[2:]:
            data = [e for e in data if e['name'].lower() != n.lower()]
            data.append({'uuid': offline_uuid(n), 'name': n})
            print('додано:', n)
    elif cmd == 'remove':
        data = [e for e in data if e['name'].lower() not in [x.lower() for x in sys.argv[2:]]]
    else:
        for e in data:
            print(e['name'], e['uuid'])
        return
    json.dump(data, open(WL, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
    subprocess.run(['python3', '/opt/minecraft/rcon.py', 'whitelist', 'reload'], check=False)


if __name__ == '__main__':
    main()
