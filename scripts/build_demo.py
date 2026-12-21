"""Monta demo/index.html (prévia do perfil) a partir do README renderizado pelo GitHub.

Uso: python scripts/build_demo.py <readme_renderizado.html>
(o HTML vem de: gh api -X POST /markdown com o README em modo gfm)
"""
import html
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
body = Path(sys.argv[1]).read_text(encoding="utf-8")


def badge(m):
    src = re.search(r'data-canonical-src="([^"]+)"', m.group(0)).group(1)
    path = html.unescape(src).split("/badge/")[1].split("?")[0]
    label, value, color = [urllib.parse.unquote(p).replace("--", "-") for p in re.split(r"(?<!-)-(?!-)", path)]
    return (f'<span class="badge"><span class="bl">{html.escape(label)}</span>'
            f'<span class="bv" style="background:#{color}">{html.escape(value)}</span></span>')


body = re.sub(r'<img [^>]*data-canonical-src="https://img\.shields\.io[^>]*>', badge, body)
body = body.replace('<a href="https', '<a target="_blank" rel="noopener" href="https')

BIO = 'Founder &amp; CEO da <a href="https://github.com/co2-lab" target="_blank" rel="noopener">@co2-lab</a> · Head de Tecnologia e Solution Architect · Pagamentos, Pix e Open Finance'
PINS = [
    ("co2-lab/anchors", "Desenvolvimento orientado a especificação para agentes de IA", "Go"),
    ("co2-lab/polvo-plugin", "Plugin do Polvo Cloud para o Claude", ""),
    ("adrielcodeco/go-tools", "Fiber + GORM: transações por request, graceful shutdown, Elastic APM", "Go"),
    ("adrielcodeco/gorm-autobatch", "Lote automático no GORM conforme a latência P95", "Go"),
    ("adrielcodeco/openid-certification-automation", "Automação da certificação OpenID Connect e FAPI", "JavaScript"),
    ("adrielcodeco/openbanking-br-certification-automation", "Automação da certificação do Open Banking Brasil", "JavaScript"),
]
pins = "".join(
    f'<div class="pin"><a href="https://github.com/{r}" target="_blank" rel="noopener">{r.split("/")[1]}</a>'
    f'<div>{html.escape(d)}</div>{f"<div>{l}</div>" if l else ""}</div>'
    for r, d, l in PINS
)

page = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prévia do perfil GitHub</title>
<meta name="claude:search" content="Prévia de um perfil de desenvolvedor no GitHub, ainda não publicado, com a identidade visual de um software studio: barra lateral com nome, bio e repositórios fixados, e um README com banner escuro em verde neon, seções em forma de elementos da tabela periódica, cartões de produtos, tabelas e tecnologias. Parece a página de perfil do GitHub em modo escuro.">
<style>
:root{{color-scheme:dark;--bg:#0d1117;--line:#30363d;--ink:#e6edf3;--muted:#8d96a0;--link:#4493f8;--green:#00ff88}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;overflow-x:clip}}
a{{color:var(--link);text-decoration:none}}a:hover{{text-decoration:underline}}
.note{{border-bottom:1px solid var(--line);background:#161b22;padding:10px 16px;text-align:center;font-size:14px;color:var(--muted)}}
.note b{{color:var(--ink)}}
.wrap{{max-width:1280px;margin:0 auto;padding:32px 16px;display:grid;grid-template-columns:296px minmax(0,1fr);gap:32px}}
@media(max-width:860px){{.wrap{{grid-template-columns:minmax(0,1fr)}}}}
aside .av{{width:100%;max-width:296px;aspect-ratio:1;border-radius:50%;border:1px solid var(--line);display:grid;place-items:center;background:radial-gradient(circle at 50% 40%,#0f1f35,#020817);font:800 72px/1 -apple-system,Segoe UI,sans-serif;color:var(--green)}}
@media(max-width:860px){{aside .av{{width:96px;font-size:30px}}}}
aside h1{{margin:16px 0 0;font-size:24px;line-height:1.25}}
aside .user{{color:var(--muted);font-size:20px;font-weight:300}}
aside .bio{{margin:16px 0}}
aside ul{{list-style:none;padding:0;margin:0;font-size:14px}}
aside li{{padding:3px 0}}
aside li span{{color:var(--muted);display:inline-block;width:72px}}
aside h2{{font-size:16px;margin:24px 0 8px;padding-top:16px;border-top:1px solid var(--line)}}
.pins{{display:grid;gap:8px}}
.pin{{border:1px solid var(--line);border-radius:6px;padding:10px 12px;font-size:13px;color:var(--muted)}}
.pin a{{font-weight:600;font-size:14px}}
.readme{{border:1px solid var(--line);border-radius:6px;padding:24px 32px}}
@media(max-width:600px){{.readme{{padding:16px}}}}
.readme .fn{{font:12px ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted);margin-bottom:16px}}
.readme img{{max-width:100%;vertical-align:middle}}
.readme h2{{border-bottom:1px solid var(--line);padding-bottom:8px;margin:24px 0 16px;font-size:24px}}
.readme h2 .anchor{{display:none}}
.readme p,.readme ul{{margin:0 0 16px}}
.readme details{{margin-bottom:16px}}
.readme summary{{cursor:pointer;padding:10px 0;font-size:17px}}
.readme table{{border-collapse:collapse;width:100%;display:block;overflow-x:auto;margin-bottom:16px}}
.readme th,.readme td{{border:1px solid var(--line);padding:6px 13px;font-size:15px}}
.readme tr:nth-child(2n){{background:#151b23}}
.badge{{display:inline-flex;margin:3px 2px;font:700 11px/1 Verdana,Geneva,sans-serif;text-transform:uppercase;letter-spacing:.08em}}
.badge span{{padding:9px 11px;color:#fff}}
.bl{{background:#555}}
.readme p[align=center]{{text-align:center}}
.readme a:has(.badge):hover{{text-decoration:none;opacity:.85}}
</style>
</head>
<body>
<div class="note"><b>Prévia</b> · como o perfil vai ficar depois de publicado. Os textos e links são os reais; nada foi publicado ainda.</div>
<div class="wrap">
<aside>
  <div class="av" aria-hidden="true">AC</div>
  <h1>Adriel Codeco</h1>
  <div class="user">adrielcodeco</div>
  <p class="bio">{BIO}</p>
  <ul>
    <li><span>Empresa</span><a href="https://github.com/co2-lab" target="_blank" rel="noopener">@co2-lab</a></li>
    <li><span>Local</span>Barra Bonita, SP, Brasil</li>
    <li><span>E-mail</span>codeco@outlook.com</li>
    <li><span>Site</span><a href="https://co2lab.io" target="_blank" rel="noopener">co2lab.io</a></li>
    <li><span>LinkedIn</span><a href="https://www.linkedin.com/in/adriel-codeco-3b057b21" target="_blank" rel="noopener">in/adriel-codeco-3b057b21</a></li>
  </ul>
  <h2>Fixados</h2>
  <div class="pins">{pins}</div>
  <p style="font-size:12px;color:var(--muted);margin-top:16px">A foto do perfil entra no lugar das iniciais.</p>
</aside>
<main class="readme">
  <div class="fn">adrielcodeco / README.md</div>
{body}
</main>
</div>
</body>
</html>
'''
out = ROOT / "demo" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(page, encoding="utf-8")
print("ok", out, len(page))
