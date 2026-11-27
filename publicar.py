"""Publica no Instagram (@kingquestofc) o post do dia que está na fila.

Estrutura da fila (servida pelo GitHub Pages):
  fila/AAAA-MM-DD/video.mp4              + legenda-video.txt      -> Reels às 9h
  fila/AAAA-MM-DD/carrossel-1.jpg ... -N + legenda-carrossel.txt  -> carrossel às 14h

Uso: python publicar.py video|carrossel [--data AAAA-MM-DD] [--teste]
Variáveis: IG_TOKEN, IG_USER_ID, PAGES_URL (ex.: https://usuario.github.io/kingquest-postagens)
"""
import argparse, datetime, json, os, pathlib, sys, time, urllib.error, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

def api():
    # token do login com Facebook (EAA...) usa graph.facebook.com; token do login do Instagram usa graph.instagram.com
    return "https://graph.facebook.com/v23.0" if os.environ.get("IG_TOKEN", "").startswith("EAA") else "https://graph.instagram.com/v23.0"


RAIZ = pathlib.Path(__file__).parent
TZ = ZoneInfo("America/Sao_Paulo")


def chamar(metodo, caminho, **params):
    params["access_token"] = os.environ["IG_TOKEN"]
    dados = urllib.parse.urlencode(params)
    if metodo == "GET":
        req = urllib.request.Request(f"{api()}/{caminho}?{dados}")
    else:
        req = urllib.request.Request(f"{api()}/{caminho}", data=dados.encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Erro da API ({e.code}): {e.read().decode()[:500]}")


def aguardar(container):
    for _ in range(60):  # até ~10 min (o vídeo precisa ser processado)
        st = chamar("GET", container, fields="status_code,status")
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            sys.exit(f"Falha no processamento: {st}")
        time.sleep(10)
    sys.exit("Tempo esgotado esperando o Instagram processar a mídia.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tipo", choices=["video", "carrossel"])
    ap.add_argument("--data", default=datetime.datetime.now(TZ).strftime("%Y-%m-%d"))
    ap.add_argument("--teste", action="store_true", help="mostra o que seria publicado, sem publicar")
    a = ap.parse_args()

    pasta = RAIZ / "fila" / a.data
    marca = pasta / f"publicado-{a.tipo}.json"
    if not pasta.exists():
        print(f"Nada na fila para {a.data}.")
        return
    if marca.exists():
        print(f"{a.tipo} de {a.data} já foi publicado.")
        return
    leg = pasta / f"legenda-{a.tipo}.txt"
    if not leg.exists():
        print(f"Sem {leg.name} em {a.data}; nada a publicar.")
        return
    legenda = leg.read_text(encoding="utf-8").strip()
    base = os.environ.get("PAGES_URL", "").rstrip("/") + f"/fila/{a.data}"

    if a.tipo == "video":
        arquivos = ["video.mp4"]
    else:
        arquivos = sorted(p.name for p in pasta.glob("carrossel-*.jpg"))
        if not 2 <= len(arquivos) <= 10:
            sys.exit("O carrossel precisa ter de 2 a 10 imagens.")
    for f in arquivos:
        if not (pasta / f).exists():
            sys.exit(f"Arquivo ausente: {pasta / f}")

    print(f"{a.tipo} {a.data}: {arquivos}\nURL base: {base}\nLegenda ({len(legenda)} caracteres):\n{legenda}\n")
    if a.teste:
        if os.environ.get("IG_TOKEN"):
            conta = chamar("GET", os.environ["IG_USER_ID"], fields="username")
            print("Conexão com a API OK, conta:", conta.get("username"))
        print("MODO TESTE: nada foi publicado.")
        return

    uid = os.environ["IG_USER_ID"]
    if a.tipo == "video":
        c = chamar("POST", f"{uid}/media", media_type="REELS", video_url=f"{base}/video.mp4",
                   caption=legenda, share_to_feed="true")["id"]
    else:
        filhos = [chamar("POST", f"{uid}/media", image_url=f"{base}/{f}", is_carousel_item="true")["id"] for f in arquivos]
        for f in filhos:
            aguardar(f)
        c = chamar("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(filhos), caption=legenda)["id"]
    aguardar(c)
    pub = chamar("POST", f"{uid}/media_publish", creation_id=c)
    marca.write_text(json.dumps({"id": pub.get("id"), "em": datetime.datetime.now(TZ).isoformat()}), encoding="utf-8")
    print("Publicado:", pub)


if __name__ == "__main__":
    main()
