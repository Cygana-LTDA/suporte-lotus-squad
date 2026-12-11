"""Gera as imagens da marca a partir de logo.png. So precisa rodar de novo se o logo mudar (pip: Pillow)."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent
SAIDA = AQUI / "arquivos"
MARCA = json.loads((AQUI / "marca.json").read_text(encoding="utf-8"))
COR, FUNDO = "#" + MARCA["cor"], "#" + MARCA["fundo"]
LOGO = Image.open(AQUI / "logo.png").convert("RGBA")
LOGO = LOGO.crop(LOGO.getbbox())


def flor(tam, folga=0.0, fundo=None):
    tela = Image.new("RGBA", (tam, tam), fundo or (0, 0, 0, 0))
    lado = tam * (1 - 2 * folga)
    k = lado / max(LOGO.size)
    img = LOGO.resize((max(1, round(LOGO.width * k)), max(1, round(LOGO.height * k))), Image.LANCZOS)
    tela.alpha_composite(img, ((tam - img.width) // 2, (tam - img.height) // 2))
    return tela


def fonte(tam, negrito=True):
    return ImageFont.truetype("segoeuib.ttf" if negrito else "segoeui.ttf", tam)


def destino(caminho):
    p = SAIDA / caminho
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


# Icones do programa e do instalador.
tamanhos = [256, 128, 64, 48, 32, 24, 16]
icones = [flor(t) for t in tamanhos]
for caminho in ("source/common/resources/aspia.ico", "source/common/resources/aspia-qs.ico",
                "installer/windows/resources/aspia.ico"):
    icones[0].save(destino(caminho), format="ICO", append_images=icones[1:],
                   sizes=[(t, t) for t in tamanhos], bitmap_format="bmp")

# Logo do cabecalho da janela (a tela reduz; maior que o tamanho mostrado para nao borrar).
flor(160).save(destino("source/common/resources/lotus.png"))

# Quadro da tela de login do Windows.
flor(128, 0.14, FUNDO).convert("RGB").save(destino("source/host/credentials/logo.bmp"))

# Instalador: faixa do topo (texto do Windows fica a esquerda) e tela de boas-vindas (texto a direita).
faixa = Image.new("RGBA", (493, 58), "white")
faixa.alpha_composite(flor(44), (436, 7))
faixa.convert("RGB").save(destino("installer/windows/resources/banner.bmp"))

tela = Image.new("RGBA", (493, 312), "white")
d = ImageDraw.Draw(tela)
d.rectangle((0, 0, 163, 312), fill=FUNDO)
d.rectangle((161, 0, 163, 312), fill=COR)
tela.alpha_composite(flor(92), (35, 78))
for texto, y, f in ((MARCA["empresa"], 186, fonte(18)), ("Suporte remoto", 212, fonte(13, False))):
    d.text((80, y), texto, fill="white" if y == 186 else "#c9bfc0", font=f, anchor="ma")
tela.convert("RGB").save(destino("installer/windows/resources/dialog.bmp"))
print("imagens geradas em", SAIDA)
