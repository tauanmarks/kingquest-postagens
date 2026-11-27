"""Renova o token do Instagram (vale 60 dias). Com GH_PAT, grava o token novo no secret IG_TOKEN do repositório."""
import base64, json, os, sys, urllib.request
from nacl import encoding, public

tok = os.environ["IG_TOKEN"]
with urllib.request.urlopen(f"https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token={tok}") as r:
    novo = json.load(r)
print("Token renovado; expira em", round(novo["expires_in"] / 86400), "dias")

pat, repo = os.environ.get("GH_PAT"), os.environ["GITHUB_REPOSITORY"]
if not pat:
    print("Sem GH_PAT: a validade foi estendida, mas o secret não foi atualizado.")
    sys.exit(0)
h = {"Authorization": f"Bearer {pat}", "Accept": "application/vnd.github+json"}
with urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{repo}/actions/secrets/public-key", headers=h)) as r:
    k = json.load(r)
cx = public.SealedBox(public.PublicKey(k["key"].encode(), encoding.Base64Encoder())).encrypt(novo["access_token"].encode())
body = json.dumps({"encrypted_value": base64.b64encode(cx).decode(), "key_id": k["key_id"]}).encode()
urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{repo}/actions/secrets/IG_TOKEN", data=body, headers=h, method="PUT"))
print("Secret IG_TOKEN atualizado.")
