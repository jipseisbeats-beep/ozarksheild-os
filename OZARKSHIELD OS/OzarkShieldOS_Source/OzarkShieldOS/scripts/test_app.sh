#!/usr/bin/env bash
set -euo pipefail
APP="config/includes.chroot/opt/ozarkshield/app.py"
python3 -m py_compile "$APP"
python3 -c "import ast,pathlib; ast.parse(pathlib.Path('$APP').read_text()); print('Syntax check passed')"
