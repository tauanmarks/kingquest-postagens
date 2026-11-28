"""Verifica, com login no kingquest.com.br, se entrou cargo novo na lista de simulados.
Se entrou: desenha um story "Simulados de <cargo> já disponíveis!" e o coloca em fila/<hoje>/story-cargo-<slug>/.
A lista conhecida fica em cargos.json (na 1ª execução só é criada, sem publicar nada).

Uso:  python cargos.py            -> verifica o site (precisa de KQ_USUARIO e KQ_SENHA)
      python cargos.py --arte "Nome do Cargo"   -> só gera a arte (teste)
Saída: imprime "NOVOS=<pastas>" para o workflow publicar."""
import datetime, json, os, pathlib, re, sys, unicodedata
from zoneinfo import ZoneInfo

RAIZ = pathlib.Path(__file__).parent
ARQ = RAIZ / "cargos.json"
TZ = ZoneInfo("America/Sao_Paulo")
A = (RAIZ / "assets").resolve().as_uri()

ICONES = {  # traço branco/amarelo 64x64
    "saude": '<rect x="25" y="8" width="14" height="48" rx="3" fill="#fff"/><rect x="8" y="25" width="48" height="14" rx="3" fill="#fff"/><circle cx="32" cy="32" r="5" fill="#FFC83D"/>',
    "educacao": '<path d="M6 16 Q19 10 32 18 Q45 10 58 16 V52 Q45 46 32 54 Q19 46 6 52 Z" fill="#fff"/><path d="M32 18 V54" stroke="#0B2F67" stroke-width="3"/><circle cx="32" cy="9" r="4" fill="#FFC83D"/>',
    "seguranca": '<path d="M12 26 Q32 10 52 26 L50 32 H14 Z" fill="#fff"/><rect x="14" y="32" width="36" height="5" rx="2" fill="#FFC83D"/><circle cx="32" cy="45" r="9" fill="#fff"/><path d="M14 64 Q14 54 32 54 Q50 54 50 64 Z" fill="#fff"/>',
    "gestao": '<rect x="8" y="20" width="48" height="34" rx="6" fill="#fff"/><path d="M24 20 V14 Q24 10 28 10 H36 Q40 10 40 14 V20" stroke="#fff" stroke-width="5" fill="none"/><rect x="8" y="32" width="48" height="5" fill="#FFC83D"/>',
    "geral": '<rect x="12" y="10" width="40" height="48" rx="6" fill="#fff"/><rect x="24" y="5" width="16" height="10" rx="3" fill="#FFC83D"/><path d="M20 30 l5 5 l9 -10 M20 46 l5 5 l9 -10" stroke="#22C98A" stroke-width="5" fill="none" stroke-linecap="round"/><rect x="38" y="30" width="8" height="4" fill="#0B2F67"/><rect x="38" y="46" width="8" height="4" fill="#0B2F67"/>',
}


def sem_acento(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def icone(cargo):
    c = sem_acento(cargo)
    if re.search(r"enferm|medic|dent|odont|fisio|farm|nutri|psico|saude|agente comunit|tecnico de enf|biomed|fono", c): return "saude"
    if re.search(r"prof|pedag|educa|monitor|cuidador|secretario escolar|ensino", c): return "educacao"
    if re.search(r"guarda|vigia|vigilan|seguran|agente de transito|fiscal", c): return "seguranca"
    if re.search(r"contad|admin|assistente|auxiliar|agente admin|tecnico|analista|tesour|escritur|digit|recepc", c): return "gestao"
    return "geral"


def arte(cargo, provas, destino):
    from playwright.sync_api import sync_playwright
    n = len(cargo)
    fs = 150 if n <= 9 else 120 if n <= 14 else 96 if n <= 22 else 78
    itens = ["Questões de todas as modalidades", "Simulados com tempo de prova", "Gabarito comentado e ranking"]
    lista = "".join(f'<div class="it"><span class="ok">✓</span>{t}</div>' for t in itens)
    qtd = f"{provas} simulados completos" if provas and provas > 1 else "Simulado completo"
    html = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>
@font-face{{font-family:Sora;font-weight:700;src:url({A}/Sora-700.ttf)}}@font-face{{font-family:Sora;font-weight:800;src:url({A}/Sora-800.ttf)}}
@font-face{{font-family:Jak;font-weight:700;src:url({A}/PlusJakartaSans-700.ttf)}}@font-face{{font-family:Jak;font-weight:800;src:url({A}/PlusJakartaSans-800.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden}}
body{{font-family:Jak;color:#fff;background:linear-gradient(170deg,#007BFC 0%,#0B2F67 48%,#061428 100%);position:relative}}
.glow{{position:absolute;width:820px;height:820px;left:130px;top:560px;border-radius:50%;background:#007BFC;filter:blur(120px);opacity:.45}}
.w{{position:absolute;left:80px;right:80px;top:270px;bottom:330px;display:flex;flex-direction:column;align-items:center;text-align:center}}
.slo{{font-family:Sora;font-weight:700;font-size:28px;color:#C7DCF5;margin-top:10px}}
.novo{{margin-top:46px;background:#FF5A66;font-family:Sora;font-weight:800;font-size:34px;letter-spacing:.06em;padding:12px 30px 14px;border-radius:14px;transform:rotate(-2deg)}}
.esc{{margin-top:44px;width:170px;height:170px;border-radius:44px;background:linear-gradient(160deg,#007BFC,#0B2F67);border:6px solid #fff;display:grid;place-items:center;box-shadow:0 20px 50px rgba(0,0,0,.4)}}
.cargo{{font-family:Sora;font-weight:800;font-size:{fs}px;line-height:1.02;letter-spacing:-.02em;text-transform:uppercase;margin-top:34px;text-shadow:0 10px 34px rgba(0,0,0,.5);overflow-wrap:anywhere}}
.tag{{margin-top:22px;background:#FFC83D;color:#061428;font-family:Sora;font-weight:800;font-size:40px;padding:10px 28px 14px;border-radius:16px;text-transform:uppercase}}
.loc{{margin-top:18px;font-weight:800;font-size:24px;letter-spacing:.14em;text-transform:uppercase}}
.lista{{margin-top:36px;width:100%;display:flex;flex-direction:column;gap:14px}}
.it{{display:flex;align-items:center;gap:16px;background:rgba(6,20,40,.6);border:2px solid rgba(255,255,255,.2);border-radius:20px;padding:16px 22px;font-weight:800;font-size:30px;text-align:left}}
.ok{{flex:none;width:46px;height:46px;border-radius:12px;background:#22C98A;color:#061428;display:grid;place-items:center;font-size:28px}}
.cta{{margin-top:auto;width:100%;display:flex;align-items:center;gap:24px;background:#FFC83D;color:#061428;border-radius:999px;padding:16px 36px 16px 16px;box-shadow:0 20px 50px rgba(0,0,0,.45)}}
.chk{{flex:none;width:100px;height:100px;border-radius:50%;background:#061428;color:#FFC83D;display:grid;place-items:center;font-size:58px;font-weight:800}}
.cta b{{display:block;font-family:Sora;font-weight:800;font-size:52px;line-height:1.05;text-transform:uppercase;text-align:left}}.cta small{{display:block;font-family:Sora;font-weight:800;font-size:30px;text-align:left;text-transform:uppercase}}
.site{{margin-top:22px;background:rgba(6,20,40,.85);font-family:Sora;font-weight:800;font-size:34px;padding:10px 32px 14px;border-radius:999px}}
</style></head><body><div class="glow"></div><div class="w">
<img src="{A}/kq-linha-negativa.svg" style="height:74px"><div class="slo">Sua preparação começa aqui!</div>
<div class="novo">NOVO NO KING QUEST</div>
<div class="esc"><svg viewBox="0 0 64 64" width="104" height="104">{ICONES[icone(cargo)]}</svg></div>
<div class="cargo" id="cargo">{cargo}</div>
<div class="tag">Simulados e questões</div><div class="loc">• São Mateus do Maranhão •</div>
<div class="lista">{lista}</div>
<div class="cta"><span class="chk">✓</span><span><small>{qtd}</small><b>já disponíveis!</b></span></div>
<div class="site">kingquest.com.br</div></div>
<script>document.fonts.ready.then(()=>{{const c=document.getElementById('cargo'),w=document.querySelector('.w');let f=parseFloat(getComputedStyle(c).fontSize);
while((c.scrollWidth>c.clientWidth+1||w.scrollHeight>w.clientHeight+1)&&f>48){{f-=4;c.style.fontSize=f+'px'}}document.body.dataset.ok=(w.scrollHeight<=w.clientHeight+1)?'1':'0'}});</script></body></html>"""
    destino.mkdir(parents=True, exist_ok=True)
    tmp = destino / "_arte.html"
    tmp.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(channel=os.environ.get("PW_CHANNEL") or None)
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(tmp.resolve().as_uri())
        pg.wait_for_function("document.body.dataset.ok !== undefined", timeout=15000)
        if pg.evaluate("document.body.dataset.ok") != "1":
            raise SystemExit(f"Arte de {cargo}: texto não coube")
        pg.screenshot(path=str(destino / "story.png"))
        b.close()
    tmp.unlink()
    from PIL import Image
    Image.open(destino / "story.png").convert("RGB").save(destino / "story.jpg", quality=93)
    (destino / "story.png").unlink()


def ler_site():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(channel=os.environ.get("PW_CHANNEL") or None)
        pg = b.new_page()
        pg.goto("https://kingquest.com.br/entrar", wait_until="networkidle")
        pg.fill("#identificador", os.environ["KQ_USUARIO"])
        pg.fill("#senha", os.environ["KQ_SENHA"])
        pg.click("button[type=submit]")
        pg.wait_for_url(re.compile(r"/(painel|areas)"), timeout=30000)
        pg.goto("https://kingquest.com.br/areas", wait_until="networkidle")
        pg.wait_for_timeout(1500)
        txt = pg.inner_text("main")
        b.close()
    # cada cartão: "<Cargo>\nPrefeitura ...\nN matérias · M provas"
    cargos = {}
    linhas = [l.strip() for l in txt.split("\n") if l.strip()]
    for i, l in enumerate(linhas):
        m = re.match(r"(\d+) matérias? · (\d+) provas?", l)
        if m and i >= 2:
            nome = linhas[i - 2] if linhas[i - 1].startswith("Prefeitura") else linhas[i - 1]
            cargos[nome] = int(m.group(2))
    if not cargos:
        raise SystemExit("Não consegui ler a lista de cargos (login ou layout mudou).")
    return cargos


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", sem_acento(s)).strip("-")


def main():
    if "--arte" in sys.argv:
        nome = sys.argv[sys.argv.index("--arte") + 1]
        arte(nome, 5, RAIZ / "teste-arte" / slug(nome))
        print("ok")
        return
    atuais = ler_site()
    print("Cargos no site:", atuais)
    if not ARQ.exists():
        json.dump(atuais, open(ARQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Primeira execução: lista salva, nada publicado.")
        print("NOVOS=")
        return
    conhecidos = json.load(open(ARQ, encoding="utf-8"))
    novos = [c for c in atuais if c not in conhecidos]
    hoje = datetime.datetime.now(TZ).strftime("%Y-%m-%d")
    pastas = []
    for c in novos:
        d = RAIZ / "fila" / hoje / f"story-cargo-{slug(c)}"
        arte(c, atuais[c], d)
        pastas.append(str(d.relative_to(RAIZ)).replace("\\", "/"))
        print("Cargo novo:", c)
    for c, n in atuais.items():
        if c in conhecidos and n > conhecidos[c]:
            print(f"Simulado novo em {c}: {conhecidos[c]} -> {n}")
    conhecidos.update(atuais)
    json.dump(conhecidos, open(ARQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("NOVOS=" + ",".join(pastas))


if __name__ == "__main__":
    main()
