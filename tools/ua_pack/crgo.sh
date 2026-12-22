#!/bin/bash
# Craftoria: перегенерувати шаблонні назви (незалежні — одночасно), зібрати пак, показати стан. bash crgo.sh
export PYTHONIOENCODING=utf-8
run() { python -X utf8 $1.py | head -${L:-1}; }
run crtags & run cr_templates & run crsets & run crspec & wait
run crsuffix; run crexpand; run cr_build
python -X utf8 crgen.py stat | head -1
