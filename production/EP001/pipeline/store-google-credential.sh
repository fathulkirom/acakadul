#!/bin/bash
set -euo pipefail
set +x

config_dir="$HOME/.config/acakadul"
config_file="$config_dir/google-tts.json"
umask 077
mkdir -p "$config_dir"

printf 'Cloud Text-to-Speech requires OAuth credentials, not an API key.\n'
printf 'This accepts an existing service-account or authorized-user JSON file.\n'
IFS= read -r -p 'Path to existing Google credential JSON: ' source_file

if [[ ! -f "$source_file" ]]; then
  printf 'Credential file not found; nothing saved.\n' >&2
  exit 2
fi
export source_file config_file
python3 - <<'PY'
import json
import os
import tempfile

source = os.path.abspath(os.path.expanduser(os.environ['source_file']))
with open(source, encoding='utf-8') as handle:
    credential = json.load(handle)
kind = credential.get('type')
valid_service = kind == 'service_account' and all(credential.get(key) for key in ('client_email', 'private_key', 'token_uri'))
valid_user = kind == 'authorized_user' and all(credential.get(key) for key in ('client_id', 'client_secret', 'refresh_token', 'token_uri'))
if not (valid_service or valid_user):
    raise SystemExit('Unsupported Google credential JSON; expected service_account or authorized_user.')

target = os.path.abspath(os.environ['config_file'])
folder = os.path.dirname(target)
fd, temporary = tempfile.mkstemp(prefix='.google-tts-', suffix='.tmp', dir=folder)
try:
    os.fchmod(fd, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as handle:
        json.dump({'credential': credential}, handle)
        handle.write('\n')
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, target)
    os.chmod(target, 0o600)
finally:
    if os.path.exists(temporary):
        os.unlink(temporary)
PY
printf 'Google OAuth credential copied locally with mode 600. Secret values were not displayed.\n'
