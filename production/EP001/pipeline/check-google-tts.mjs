import { createSign } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { join } from 'node:path';

const credentialPath = join(homedir(), '.config', 'acakadul', 'google-tts.json');
const tokenScope = 'https://www.googleapis.com/auth/cloud-platform';

async function postForm(url, values) {
  const response = await fetch(url, {
    method: 'POST',
    headers: { 'content-type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams(values),
    signal: AbortSignal.timeout(20_000),
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok || typeof body.access_token !== 'string') {
    const reason = body.error ?? body.error_description ?? `HTTP_${response.status}`;
    throw new Error(`OAuth token exchange failed (${String(reason).slice(0, 120)})`);
  }
  return body.access_token;
}

async function getAccessToken(credential) {
  if (credential.type === 'authorized_user') {
    return postForm(credential.token_uri, {
      client_id: credential.client_id,
      client_secret: credential.client_secret,
      refresh_token: credential.refresh_token,
      grant_type: 'refresh_token',
    });
  }

  if (credential.type === 'service_account') {
    const now = Math.floor(Date.now() / 1000);
    const encode = (value) => Buffer.from(JSON.stringify(value)).toString('base64url');
    const unsigned = `${encode({ alg: 'RS256', typ: 'JWT' })}.${encode({
      iss: credential.client_email,
      scope: tokenScope,
      aud: credential.token_uri,
      iat: now,
      exp: now + 3600,
    })}`;
    const signer = createSign('RSA-SHA256');
    signer.update(unsigned);
    signer.end();
    const assertion = `${unsigned}.${signer.sign(credential.private_key).toString('base64url')}`;
    return postForm(credential.token_uri, {
      grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer',
      assertion,
    });
  }

  throw new Error('Credential must be a service_account or authorized_user JSON object');
}

async function main() {
  let stored;
  try {
    stored = JSON.parse(await readFile(credentialPath, 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') throw new Error(`OAuth credential file is missing: ${credentialPath}`);
    if (error instanceof SyntaxError) throw new Error('OAuth credential file is not valid JSON');
    throw error;
  }
  const credential = stored.credential ?? stored;
  if (credential.type !== 'service_account' && credential.type !== 'authorized_user') {
    throw new Error('Stored credential is not OAuth JSON; replace the API key with a Google OAuth credential');
  }

  const accessToken = await getAccessToken(credential);
  const response = await fetch('https://texttospeech.googleapis.com/v1/voices?languageCode=id-ID', {
    headers: { authorization: `Bearer ${accessToken}` },
    signal: AbortSignal.timeout(20_000),
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const status = body.error?.status ?? `HTTP_${response.status}`;
    throw new Error(`Cloud Text-to-Speech voice catalog request failed (${status})`);
  }
  const voices = (body.voices ?? []).filter((voice) => voice.name?.includes('Wavenet'));
  process.stdout.write(`oauth=authenticated\nvoice_catalog=accessible\nid_id_wavenet_count=${voices.length}\n`);
  for (const voice of voices) process.stdout.write(`${voice.name} | ${voice.ssmlGender ?? 'unknown'}\n`);
}

main().catch((error) => {
  process.stderr.write(`${error.message}\n`);
  process.exitCode = 1;
});
