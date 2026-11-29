#!/bin/bash
# Щоденний бекап світу Capitalism: зберігає світ, пакує в архів, тримає 7 останніх.
set -u
SRV=/opt/minecraft/server
DST=/opt/minecraft/backups
RCON="python3 /opt/minecraft/rcon.py"
STAMP=$(date +%F_%H%M)
mkdir -p "$DST"
if systemctl is-active --quiet minecraft; then
  $RCON say "Бекап світу..." >/dev/null 2>&1
  $RCON save-off >/dev/null 2>&1
  $RCON save-all flush >/dev/null 2>&1
  sleep 10
fi
tar -czf "$DST/world-$STAMP.tgz" -C "$SRV" world
if systemctl is-active --quiet minecraft; then
  $RCON save-on >/dev/null 2>&1
  $RCON say "Бекап готовий." >/dev/null 2>&1
fi
ls -1t "$DST"/world-*.tgz | tail -n +8 | xargs -r rm -f
echo "backup ok: $DST/world-$STAMP.tgz"
