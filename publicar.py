"""Publica no Instagram (@kingquestofc) o post do dia que está na fila.

Estrutura da fila (servida pelo GitHub Pages):
  fila/AAAA-MM-DD/09h-simulado-video/      video.mp4 + legenda.txt
  fila/AAAA-MM-DD/12h-simulado-carrossel/  carrossel-1.jpg ... -N + legenda.txt
  fila/AAAA-MM-DD/16h-questao-do-dia/      video.mp4 + legenda.txt
  fila/AAAA-MM-DD/20h-questao-da-noite/    carrossel-1.jpg ... -N + legenda.txt

Uso: python publicar.py <horario> [--data AAAA-MM-DD] [--teste]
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
        msg = f"Erro da API ({e.code}) em {metodo} {caminho.split('/')[-1]} {params.get('media_type', '')}: {e.read().decode()[:500]}"
        print("::error::" + msg)   # aparece como anotação no GitHub
        sys.exit(msg)


def conta_ig():
    """ID da conta do Instagram. Com token do Facebook, descobre pela Página vinculada."""
    if not os.environ.get("IG_TOKEN", "").startswith("EAA"):
        return os.environ["IG_USER_ID"]
    pags = chamar("GET", "me/accounts", fields="name,instagram_business_account{id,username}").get("data", [])
    for p in pags:
        ig = p.get("instagram_business_account")
        if ig:
            print(f"Página '{p['name']}' -> Instagram @{ig.get('username')} ({ig['id']})")
            return ig["id"]
    sys.exit(f"Nenhuma Página com Instagram vinculado foi encontrada para este token. Páginas vistas: {[p.get('name') for p in pags]}")


def aguardar(container):
    for _ in range(60):  # até ~10 min (o vídeo precisa ser processado)
        st = chamar("GET", container, fields="status_code,status")
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            print(f"::error::Falha no processamento: {st}")
            sys.exit(f"Falha no processamento: {st}")
        time.sleep(10)
    sys.exit("Tempo esgotado esperando o Instagram processar a mídia.")


# horários (Brasília) -> pasta dentro de fila/AAAA-MM-DD/
HORARIOS = {
    "09h-simulado-video": "video",       # questão de simulado em vídeo
    "12h-simulado-carrossel": "carrossel",  # questão de simulado em carrossel
    "16h-questao-do-dia": "video",       # questão do dia em vídeo
    "20h-questao-da-noite": "carrossel",  # questão da noite em carrossel
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("horario", choices=list(HORARIOS) + ["pendentes"])
    ap.add_argument("--data", default=datetime.datetime.now(TZ).strftime("%Y-%m-%d"))
    ap.add_argument("--teste", action="store_true", help="mostra o que seria publicado, sem publicar")
    a = ap.parse_args()
    if a.horario == "pendentes":
        # o agendamento do GitHub atrasa horas: publica o que já venceu HOJE e ainda não saiu (até 4 h depois)
        agora = datetime.datetime.now(TZ)
        falhas = []
        for h in HORARIOS:
            if 0 <= agora.hour + agora.minute / 60 - int(h[:2]) < 4:
                pasta = RAIZ / "fila" / agora.strftime("%Y-%m-%d") / h
                fm = pasta / "falha.json"   # no máximo 2 tentativas, com 1 h entre elas (não insistir se a Meta bloquear)
                f = json.loads(fm.read_text(encoding="utf-8")) if fm.exists() else {"n": 0, "t": 0}
                if not (pasta / "publicado.json").exists() and (f["n"] >= 2 or time.time() - f["t"] < 3600):
                    print(h, "aguardando/desistiu após falhas:", f["n"])
                    continue
                try:
                    publicar(argparse.Namespace(horario=h, data=agora.strftime("%Y-%m-%d"), teste=a.teste))
                except SystemExit as e:
                    falhas.append(f"{h}: {e}")
                    if not a.teste:
                        fm.write_text(json.dumps({"n": f["n"] + 1, "t": time.time(), "erro": str(e)[:300]}), encoding="utf-8")
        if falhas:
            sys.exit(" | ".join(falhas))
        return
    publicar(a)


def publicar(a):
    a.tipo = HORARIOS[a.horario]

    pasta = RAIZ / "fila" / a.data / a.horario
    marca = pasta / "publicado.json"
    if not pasta.exists():
        print(f"Nada na fila para {a.data} {a.horario}.")
        return
    if marca.exists():
        print(f"{a.horario} de {a.data} já foi publicado.")
        return
    leg = pasta / "legenda.txt"
    if not leg.exists():
        print(f"Sem legenda.txt em {a.data}/{a.horario}; nada a publicar.")
        return
    legenda = leg.read_text(encoding="utf-8").strip()
    base = os.environ.get("PAGES_URL", "").rstrip("/") + f"/fila/{a.data}/{a.horario}"

    if a.tipo == "video":
        arquivos = ["video.mp4"]
    else:
        arquivos = sorted(p.name for p in pasta.glob("carrossel-*.jpg"))
        if not 2 <= len(arquivos) <= 10:
            sys.exit("O carrossel precisa ter de 2 a 10 imagens.")
    for f in arquivos:
        if not (pasta / f).exists():
            sys.exit(f"Arquivo ausente: {pasta / f}")

    if a.tipo == "carrossel":
        print("Stories:", sorted(p.name for p in pasta.glob("story-*.jpg")))
    print(f"{a.horario} {a.data}: {arquivos}\nURL base: {base}\nLegenda ({len(legenda)} caracteres):\n{legenda}\n")
    if a.teste:
        if os.environ.get("IG_TOKEN"):
            conta = chamar("GET", conta_ig(), fields="username")
            print("Conexão com a API OK, conta:", conta.get("username"))
        print("MODO TESTE: nada foi publicado.")
        return

    uid = conta_ig()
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
    print("Publicado:", pub)
    # marca já aqui: se algo falhar depois, o post não sai duplicado
    marca.write_text(json.dumps({"id": pub.get("id"), "arquivos": arquivos}), encoding="utf-8")
    # carrossel: republica cada página como story (mesma arte, no formato vertical)
    stories = sorted(p.name for p in pasta.glob("story-*.jpg")) if a.tipo == "carrossel" else []
    feitos = []
    for f in stories:
        try:
            s = chamar("POST", f"{uid}/media", media_type="STORIES", image_url=f"{base}/{f}")["id"]
            aguardar(s)
            feitos.append(chamar("POST", f"{uid}/media_publish", creation_id=s).get("id"))
            print("Story publicado:", f)
        except SystemExit as e:  # falha num story não desfaz o post
            print("Falha no story", f, e)
    marca.write_text(json.dumps({"id": pub.get("id"), "stories": feitos, "em": datetime.datetime.now(TZ).isoformat(), "arquivos": arquivos + stories}), encoding="utf-8")
    # libera espaço: a mídia já está no Instagram (o GitHub Pages tem limite de 1 GB)
    for f in arquivos + stories:
        (pasta / f).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
