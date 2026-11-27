"""Confere a validade do token.
- Token do login com Facebook (EAA...): avisa (falha o workflow, e o GitHub manda e-mail) quando faltam 7 dias ou menos.
- Token do login do Instagram: renova por mais 60 dias.
"""
import datetime, json, os, sys, urllib.request

tok = os.environ["IG_TOKEN"]
if tok.startswith("EAA"):
    with urllib.request.urlopen(f"https://graph.facebook.com/debug_token?input_token={tok}&access_token={tok}") as r:
        d = json.load(r)["data"]
    if not d.get("is_valid"):
        sys.exit("O token IG_TOKEN não é mais válido. Gere um novo e atualize o secret.")
    exp = d.get("data_access_expires_at") if not d.get("expires_at") else d["expires_at"]
    if not exp:
        print("Token sem data de expiração.")
        sys.exit(0)
    dias = (datetime.datetime.fromtimestamp(exp) - datetime.datetime.now()).days
    print(f"Token válido por mais {dias} dias.")
    if dias <= 7:
        sys.exit(f"ATENÇÃO: o token vence em {dias} dias. Gere um novo (Graph API Explorer > Extend Access Token) e atualize o secret IG_TOKEN.")
else:
    with urllib.request.urlopen(f"https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token={tok}") as r:
        novo = json.load(r)
    print("Token renovado; expira em", round(novo["expires_in"] / 86400), "dias")
