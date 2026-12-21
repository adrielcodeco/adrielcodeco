"""Gera os SVGs do perfil (pasta profile/) com a identidade da CO2 Lab.

Precisa de fonttools + brotli (para embutir as fontes):
    pip install fonttools brotli
    python scripts/gen.py

As fontes (OFL) não ficam no repositório. Baixe uma vez para assets/:
    curl -sL -o assets/Michroma.ttf https://github.com/google/fonts/raw/main/ofl/michroma/Michroma-Regular.ttf
    curl -sL -o assets/DMSans.ttf "https://github.com/google/fonts/raw/main/ofl/dmsans/DMSans%5Bopsz,wght%5D.ttf"
    curl -sL -o assets/FiraCode.ttf "https://github.com/google/fonts/raw/main/ofl/firacode/FiraCode%5Bwght%5D.ttf"
"""
import base64
import io
import math
import re
from pathlib import Path
from xml.sax.saxutils import escape as esc

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "profile"
ASSETS = ROOT / "assets"
OUT.mkdir(exist_ok=True)

# Cores da identidade da CO2 Lab (co2lab.io)
BG = "#020817"
CARD = "#0f1f35"
SURF = "#0d1829"
BORDER = "#1e3a5f"
BORDER2 = "#2d5a9e"
GREEN = "#00ff88"
GREEN_DIM = "#00cc6a"
BLUE = "#38bdf8"
ORANGE = "#fb923c"
TEXT = "#e8f4fd"
TEXT2 = "#8ab4d4"
MUTED = "#4a7fa8"

# Fontes do site: Michroma (títulos), DM Sans (texto), Fira Code (código)
FONTS = {
    "Michroma": ASSETS / "Michroma.ttf",
    "DM Sans": ASSETS / "DMSans.ttf",
    "Fira Code": ASSETS / "FiraCode.ttf",
}
HEAD = "Michroma, 'DM Sans', sans-serif"
SANS = "'DM Sans', -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'Fira Code', ui-monospace, Menlo, Consolas, monospace"
FAMILY_KEY = {"Michroma": "Michroma", "DM Sans": "'DM Sans'", "Fira Code": "'Fira Code'"}

LOGO = "data:image/png;base64," + base64.b64encode((ASSETS / "co2lab-logo.png").read_bytes()).decode()


def font_face(family, text):
    """Embute só os caracteres usados, em woff2."""
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    opts.name_IDs = []
    opts.notdef_outline = True
    font = TTFont(FONTS[family])
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=[ord(c) for c in set(text) | {" "}])
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:'{family}';src:url(data:font/woff2;base64,{data}) format('woff2');font-weight:100 900;}}"


def svg(w, h, body, title):
    faces = []
    for fam, key in FAMILY_KEY.items():
        texts = [re.sub(r"<[^>]+>", "", m.group(2))
                 for m in re.finditer(r'font-family="([^"]*)"[^>]*>(.*?)</text>', body, re.S)
                 if m.group(1).startswith(key)]
        if texts:
            raw = "".join(texts).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
            faces.append(font_face(fam, raw))
    style = f"<style>{''.join(faces)}</style>" if faces else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<defs>{style}</defs>
{body}
</svg>
"""


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"ok {name} ({len(content)//1024} KB)")


def grid(w, h, step=48, op=0.28):
    lines = [f'<line x1="{x}" y1="0" x2="{x}" y2="{h}"/>' for x in range(0, w + 1, step)]
    lines += [f'<line x1="0" y1="{y}" x2="{w}" y2="{y}"/>' for y in range(0, h + 1, step)]
    return f'<g stroke="{BORDER}" stroke-width="1" opacity="{op}">{"".join(lines)}</g>'


# ---------- Banner: logo da CO2 Lab com os produtos em órbita ----------
ORBIT = ["MIF", "Anchors", "Polvo Cloud", "WorldTree", "job-ninja", "Bavel", "SS", "Polygons World"]
LIVE = {"MIF", "Anchors", "Polvo Cloud"}


def header():
    w, h = 1200, 400
    cx, cy, r = 930, 200, 168
    tags = []
    for i, name in enumerate(ORBIT):
        a = -math.pi / 2 + i * 2 * math.pi / len(ORBIT)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        tw = len(name) * 8.2 + 22
        live = name in LIVE
        tags.append(
            f'<rect x="{x - tw/2:.1f}" y="{y - 13:.1f}" width="{tw:.1f}" height="26" rx="6" fill="{BG}" stroke="{GREEN_DIM if live else BORDER2}"/>'
            f'<text x="{x:.1f}" y="{y + 5:.1f}" text-anchor="middle" font-family="{MONO}" font-size="13" font-weight="500" fill="{GREEN if live else TEXT2}">{esc(name)}</text>'
        )
    body = f"""
<defs>
  <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{GREEN}" stop-opacity="0.20"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="glowL" cx="0" cy="0.7" r="0.7">
    <stop offset="0" stop-color="{GREEN}" stop-opacity="0.09"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="grad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{GREEN}"/><stop offset="1" stop-color="{BLUE}"/>
  </linearGradient>
  <clipPath id="r"><rect width="{w}" height="{h}" rx="22"/></clipPath>
</defs>
<g clip-path="url(#r)">
  <rect width="{w}" height="{h}" fill="{BG}"/>
  {grid(w, h)}
  <rect width="{w}" height="{h}" fill="url(#glowL)"/>
  <circle cx="{cx}" cy="{cy}" r="250" fill="url(#glow)"/>
</g>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="22" fill="none" stroke="{BORDER}"/>

<text x="60" y="86" font-family="{MONO}" font-size="15" font-weight="500" letter-spacing="2.5" fill="{GREEN}">FOUNDER &amp; CEO<tspan fill="{MUTED}" dx="14">——  CO2LAB.IO</tspan></text>
<text x="56" y="160" font-family="{HEAD}" font-size="52" fill="{TEXT}">Adriel</text>
<text x="56" y="228" font-family="{HEAD}" font-size="52" fill="url(#grad)">Codeço.</text>
<text x="60" y="280" font-family="{SANS}" font-size="22" font-weight="600" fill="{TEXT}">Head de Tecnologia · Solution Architect</text>
<text x="60" y="312" font-family="{SANS}" font-size="18" fill="{TEXT2}">18+ anos em software · pagamentos, Pix e Open Finance · produtos com IA</text>
<text x="60" y="354" font-family="{MONO}" font-size="15" fill="{MUTED}">github.com/<tspan fill="{GREEN}">co2-lab</tspan></text>

<g fill="none" stroke-width="1.2">
  <circle cx="{cx}" cy="{cy}" r="{r}" stroke="{BORDER}"/>
  <circle cx="{cx}" cy="{cy}" r="{r + 24}" stroke="{BORDER}" stroke-dasharray="2 7" opacity="0.8">
    <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="90s" repeatCount="indefinite"/>
  </circle>
</g>
<circle r="4" fill="{GREEN}">
  <animateMotion dur="16s" repeatCount="indefinite" path="M{cx + r},{cy} a{r},{r} 0 1,1 -{2*r},0 a{r},{r} 0 1,1 {2*r},0"/>
</circle>
<image x="{cx - 118}" y="{cy - 118}" width="236" height="236" href="{LOGO}" xlink:href="{LOGO}"/>
{''.join(tags)}
"""
    save("header.svg", svg(w, h, body, "Adriel Codeço — Founder & CEO da CO2 Lab, Head de Tecnologia e Solution Architect"))


# ---------- Cabeçalhos de seção: um elemento da tabela periódica ----------
def section(name, z, sym, elem, label, sub, color):
    # fundo escuro próprio: fica legível no tema claro e no escuro do GitHub
    w, h = 1200, 124
    body = f"""
<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="18" fill="{BG}" stroke="{BORDER}"/>
<g clip-path="url(#c)">{grid(w, h, step=31, op=0.22)}</g>
<rect x="12" y="12" width="100" height="100" rx="12" fill="{CARD}" stroke="{color}" stroke-width="2.5"/>
<text x="24" y="36" font-family="{MONO}" font-size="15" fill="{color}">{z}</text>
<text x="62" y="80" text-anchor="middle" font-family="{HEAD}" font-size="32" fill="{TEXT}">{esc(sym)}</text>
<text x="62" y="102" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{TEXT2}">{esc(elem)}</text>
<text x="142" y="64" font-family="{HEAD}" font-size="26" fill="{TEXT}">{esc(label)}</text>
<text x="143" y="96" font-family="{MONO}" font-size="16" fill="{MUTED}">{esc(sub)}</text>
"""
    save(name, svg(w, h, body, f"{sym} · {label}"))


# ---------- Números ----------
def numeros():
    w, h = 1200, 170
    cols = [
        ("18+", "anos", "de experiência em software", GREEN),
        ("Full stack", "", "web, mobile, desktop, APIs e serviços", BLUE),
        ("12+", "linguagens", "de C# e VB.NET a Go e TypeScript", ORANGE),
    ]
    gap = 24
    cw = (w - 2 * gap) / 3
    parts = []
    for i, (big, unit, small, color) in enumerate(cols):
        x = i * (cw + gap)
        parts.append(f'<rect x="{x+1}" y="1" width="{cw-2}" height="{h-2}" rx="14" fill="{SURF}" stroke="{BORDER}"/>')
        parts.append(f'<text x="{x+32}" y="90" font-family="{SANS}" font-size="56" font-weight="800" fill="{color}">{esc(big)}<tspan font-family="{SANS}" font-size="24" font-weight="700" fill="{TEXT}" dx="14">{esc(unit)}</tspan></text>')
        parts.append(f'<text x="{x+32}" y="130" font-family="{SANS}" font-size="18" fill="{TEXT2}">{esc(small)}</text>')
    save("numeros.svg", svg(w, h, "\n".join(parts), "18+ anos de experiência; full stack: web, mobile, desktop, APIs e serviços; 12+ linguagens, de C# e VB.NET a Go e TypeScript"))


# ---------- Cartões de produto ----------
def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + 1 > n:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    lines.append(cur)
    return lines


def produto(name, titulo, status, desc, tags, url, color):
    w, h = 1200, 200
    parts = [
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="18" fill="{SURF}" stroke="{BORDER}"/>',
        f'<circle cx="60" cy="56" r="18" fill="none" stroke="{color}" stroke-width="2"/>',
        f'<circle cx="60" cy="56" r="6" fill="{color}"/>',
        f'<text x="94" y="67" font-family="{HEAD}" font-size="26" fill="{TEXT}">{esc(titulo)}</text>',
    ]
    sx = 94 + len(titulo) * 24 + 20
    sw = len(status) * 9 + 28
    parts.append(f'<rect x="{sx}" y="41" width="{sw}" height="30" rx="15" fill="none" stroke="{color}"/>')
    parts.append(f'<text x="{sx + sw/2}" y="61" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{color}">{esc(status)}</text>')
    for i, line in enumerate(wrap(desc, 108)):
        parts.append(f'<text x="42" y="{110 + i*26}" font-family="{SANS}" font-size="19" fill="{TEXT2}">{esc(line)}</text>')
    x = 42
    for t in tags:
        tw = len(t) * 8.4 + 24
        parts.append(f'<rect x="{x}" y="152" width="{tw}" height="28" rx="7" fill="{CARD}" stroke="{BORDER}"/>')
        parts.append(f'<text x="{x + tw/2}" y="171" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{TEXT}">{esc(t)}</text>')
        x += tw + 10
    parts.append(f'<text x="{w-40}" y="171" text-anchor="end" font-family="{MONO}" font-size="15" fill="{color}">{esc(url)} ↗</text>')
    save(name, svg(w, h, "\n".join(parts), f"{titulo} — {desc}"))


# ---------- Stack ----------
def stack():
    grupos = [
        ("Backend", ["Go", "Node.js", "TypeScript", "C# / .NET", "Python"], GREEN),
        ("Cloud e dados", ["AWS", "Kubernetes", "Docker", "PostgreSQL", "DynamoDB"], BLUE),
        ("Fintech", ["Pix", "Open Finance", "OpenID / FAPI", "Core bancário"], ORANGE),
        ("IA", ["Claude", "Gemini", "OpenAI", "MCP", "Agentes de IA"], GREEN),
        ("Frontend e mobile", ["React", "Next.js", "React Native / Expo"], BLUE),
    ]
    w = 1200
    row_h = 62
    h = 40 + len(grupos) * row_h
    parts = [f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="18" fill="{SURF}" stroke="{BORDER}"/>']
    for i, (g, items, color) in enumerate(grupos):
        y = 30 + i * row_h
        parts.append(f'<circle cx="46" cy="{y+20}" r="6" fill="{color}"/>')
        parts.append(f'<text x="66" y="{y+27}" font-family="{SANS}" font-size="20" font-weight="700" fill="{TEXT}">{esc(g)}</text>')
        x = 290
        for it in items:
            tw = len(it) * 10 + 34
            parts.append(f'<rect x="{x}" y="{y}" width="{tw}" height="40" rx="10" fill="{CARD}" stroke="{BORDER}"/>')
            parts.append(f'<text x="{x + tw/2}" y="{y+26}" text-anchor="middle" font-family="{MONO}" font-size="16" fill="{TEXT}">{esc(it)}</text>')
            x += tw + 12
    save("stack.svg", svg(w, h, "\n".join(parts), "Tecnologias: " + "; ".join(f"{g}: {', '.join(i)}" for g, i, _ in grupos)))


# ---------- Rodapé ----------
def footer():
    w, h = 1200, 130
    body = f"""
<line x1="0" y1="65" x2="{w}" y2="65" stroke="{BORDER}" stroke-width="1.5"/>
<rect x="410" y="20" width="380" height="90" rx="45" fill="{BG}" stroke="{BORDER}"/>
<image x="426" y="25" width="80" height="80" href="{LOGO}" xlink:href="{LOGO}"/>
<text x="524" y="60" font-family="{HEAD}" font-size="17" fill="{TEXT}">CO2 LAB</text>
<text x="524" y="86" font-family="{MONO}" font-size="14" fill="{GREEN}">um laboratório de ideias</text>
"""
    save("footer.svg", svg(w, h, body, "CO2 Lab — um laboratório de ideias"))


header()
section("sobre.svg", 63, "Eu", "Európio", "Sobre mim", "quem sou e o que já fiz", GREEN)
section("produtos.svg", 46, "Pd", "Paládio", "Produtos da CO2 Lab", "da especificação à operação", BLUE)
section("opensource.svg", 76, "Os", "Ósmio", "Código aberto", "open source", ORANGE)
section("tecnologias.svg", 52, "Te", "Telúrio", "Tecnologias", "com o que trabalho", GREEN)
section("contato.svg", 27, "Co", "Cobalto", "Contato", "vamos conversar", BLUE)
numeros()
produto("mif.svg", "MIF", "lançado",
        "Gestão financeira para famílias: gastos, faturas, orçamento e metas num app compartilhado. A IA extrai os dados de faturas, extratos e recibos. Empresas podem oferecer como benefício.",
        ["iOS", "Android", "React Native / Expo", "AWS serverless", "IA"], "mif.finance", BLUE)
produto("polvo.svg", "Polvo Cloud", "lançado",
        "Central de controle para agentes de IA. Conecta as máquinas onde rodam Claude Code, Codex e outros agentes, para abrir sessões, aprovar permissões e acompanhar o trabalho sem acessar cada máquina.",
        ["SaaS", "Go", "MCP", "CLI"], "polvocloud.dev", ORANGE)
produto("anchors.svg", "Anchors", "lançado · open source",
        "Framework de desenvolvimento orientado a especificação para trabalho com agentes de IA. Mantém specs, planos e testes coerentes com o código entre uma sessão e outra.",
        ["Go", "CLI", "Homebrew", "winget"], "anchors.co2lab.io", GREEN)
stack()
footer()
