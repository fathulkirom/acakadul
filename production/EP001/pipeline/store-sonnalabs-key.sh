#!/bin/bash
set -euo pipefail
set +x

config_dir="$HOME/.config/acakadul"
config_file="$config_dir/sonnalabs.json"
umask 077
mkdir -p "$config_dir"

printf 'SonnaLabs API key akan dibaca tersembunyi dan disimpan lokal.\n'
IFS= read -r -s -p 'SonnaLabs API key: ' sonnalabs_api_key
printf '\n'
if [[ -z "$sonnalabs_api_key" || "$sonnalabs_api_key" != sona_sk_* ]]; then
  printf 'Key kosong atau format bukan sona_sk_...; tidak ada yang disimpan.\n' >&2
  exit 2
fi
export sonnalabs_api_key config_file
python3 - <<'PY'
import json
import os
import tempfile

target = os.path.abspath(os.environ['config_file'])
directory = os.path.dirname(target)
fd, temporary = tempfile.mkstemp(prefix='.sonnalabs-', suffix='.tmp', dir=directory)
try:
    os.fchmod(fd, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as handle:
        json.dump({'api_key': os.environ['sonnalabs_api_key']}, handle)
        handle.write('\n')
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, target)
    os.chmod(target, 0o600)
finally:
    if os.path.exists(temporary):
        os.unlink(temporary)
PY
unset sonnalabs_api_key
printf 'SonnaLabs API key tersimpan dengan mode 600. Nilainya tidak ditampilkan.\n'
