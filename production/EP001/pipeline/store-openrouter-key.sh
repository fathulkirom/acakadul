#!/bin/bash
set -euo pipefail
set +x

config_dir="$HOME/.config/acakadul"
config_file="$config_dir/openrouter.json"
umask 077
mkdir -p "$config_dir"

printf 'OpenRouter API key akan dibaca tersembunyi dan disimpan lokal.\n'
IFS= read -r -s -p 'OpenRouter API key: ' openrouter_api_key
printf '\n'
if [[ -z "$openrouter_api_key" ]]; then
  printf 'Key kosong; tidak ada yang disimpan.\n' >&2
  exit 2
fi
export openrouter_api_key config_file
python3 - <<'PY'
import json
import os
import tempfile

target = os.path.abspath(os.environ['config_file'])
directory = os.path.dirname(target)
fd, temporary = tempfile.mkstemp(prefix='.openrouter-', suffix='.tmp', dir=directory)
try:
    os.fchmod(fd, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as handle:
        json.dump({'api_key': os.environ['openrouter_api_key']}, handle)
        handle.write('\n')
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, target)
    os.chmod(target, 0o600)
finally:
    if os.path.exists(temporary):
        os.unlink(temporary)
PY
unset openrouter_api_key
printf 'OpenRouter API key tersimpan dengan mode 600. Nilainya tidak ditampilkan.\n'
