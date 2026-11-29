#!/usr/bin/env python3
"""Мінімальний RCON-клієнт для сервера Capitalism: rcon.py <команда...>. Пароль бере з server.properties."""
import socket, struct, sys

PROPS = '/opt/minecraft/server/server.properties'


def props():
    d = {}
    for line in open(PROPS, encoding='utf-8'):
        if '=' in line and not line.startswith('#'):
            k, v = line.rstrip('\n').split('=', 1)
            d[k] = v
    return d


def packet(rid, kind, body):
    data = struct.pack('<ii', rid, kind) + body.encode('utf-8') + b'\x00\x00'
    return struct.pack('<i', len(data)) + data


def recv(sock):
    raw = b''
    while len(raw) < 4:
        raw += sock.recv(4 - len(raw))
    n = struct.unpack('<i', raw)[0]
    data = b''
    while len(data) < n:
        data += sock.recv(n - len(data))
    rid, kind = struct.unpack('<ii', data[:8])
    return rid, data[8:-2].decode('utf-8', 'replace')


def main():
    p = props()
    s = socket.create_connection(('127.0.0.1', int(p.get('rcon.port', 25575))), timeout=30)
    s.sendall(packet(1, 3, p['rcon.password']))
    rid, _ = recv(s)
    if rid == -1:
        sys.exit('RCON: невірний пароль')
    s.sendall(packet(2, 2, ' '.join(sys.argv[1:])))
    _, out = recv(s)
    print(out)


if __name__ == '__main__':
    main()
