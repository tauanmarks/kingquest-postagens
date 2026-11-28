"""Monta stories 1080x1920 a partir das páginas de um carrossel (1080x1350), no fundo da marca.
A página fica inteira, centralizada na área segura dos stories (y 260–1580).
Uso: python stories.py fila/AAAA-MM-DD/12h-simulado-carrossel [...]"""
import pathlib, sys
from PIL import Image, ImageDraw

W, H = 1080, 1920
LARG = 960                       # largura da página dentro do story
ALT = round(1350 * LARG / 1080)  # 1200
TOPO = 330                       # fica entre y 330 e 1530


def fundo():
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    cores = [(0, 123, 252), (11, 47, 103), (6, 20, 40)]
    for y in range(H):
        t = y / (H - 1)
        a, b, k = (cores[0], cores[1], t / .52) if t < .52 else (cores[1], cores[2], (t - .52) / .48)
        d.line([(0, y), (W, y)], fill=tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3)))
    return im


def montar(pasta):
    pasta = pathlib.Path(pasta)
    for f in sorted(pasta.glob("carrossel-*.jpg")):
        n = f.stem.split("-")[1]
        pag = Image.open(f).convert("RGB").resize((LARG, ALT), Image.LANCZOS)
        im = fundo()
        sombra = Image.new("RGBA", (LARG + 40, ALT + 40), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle([20, 26, LARG + 20, ALT + 26], 36, fill=(0, 0, 0, 90))
        im.paste(sombra, ((W - LARG) // 2 - 20, TOPO - 20), sombra)
        mask = Image.new("L", (LARG, ALT), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, LARG, ALT], 32, fill=255)
        im.paste(pag, ((W - LARG) // 2, TOPO), mask)
        im.save(pasta / f"story-{n}.jpg", quality=92)
    return sorted(p.name for p in pasta.glob("story-*.jpg"))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p, montar(p))
