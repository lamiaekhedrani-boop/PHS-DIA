"""Rend les sources Markdown en HTML local pour impression Chromium.
Usage: /chemin/venv/bin/python tools/docs/render.py
Aucun accès DB, Docker ou entraînement; pas de requête réseau.
"""
from pathlib import Path
import markdown

ROOT = Path(__file__).resolve().parents[2]
OUT = Path('/tmp/phs-design-html')
OUT.mkdir(exist_ok=True)
CSS = '''
@page { size: A4; margin: 18mm 15mm 18mm; }
body { font: 11pt/1.45 Arial, sans-serif; color:#172554; }
h1 { font-size:26pt; color:#1E40AF; border-bottom:3px solid #0D9488; padding-bottom:10px; }
h2 { font-size:17pt; color:#1E40AF; margin-top:24px; break-after:avoid; }
h3 { font-size:13pt; color:#0F766E; break-after:avoid; }
h4,h5 { font-size:11.5pt; color:#1E40AF; break-after:avoid; margin-bottom:5px; }
p,li { orphans:3; widows:3; }
a { color:#1E40AF; text-decoration:none; overflow-wrap:anywhere; }
table { border-collapse:collapse; width:100%; font-size:9pt; margin:10px 0; }
th,td { border:1px solid #CBD5E1; padding:5px; vertical-align:top; overflow-wrap:anywhere; }
th { background:#EFF6FF; color:#1E40AF; }
tr { break-inside:avoid; } thead { display:table-header-group; }
table:first-of-type th:first-child { white-space:nowrap; }
code { font:9pt monospace; overflow-wrap:anywhere; } pre { white-space:pre-wrap; background:#F8FAFF; padding:10px; }
.diagram { break-before:page; }
img { display:block; max-width:100%; max-height:240mm; margin:12px auto; object-fit:contain; break-inside:avoid; }
blockquote { border-left:3px solid #0D9488; padding-left:10px; color:#475569; }
.toc { background:#F8FAFF; padding:10px; } .toc ul { padding-left:18px; }
'''
for stem in ('SRS_PHS-DIA_v2.0','SDD_PHS-DIA_v2.0'):
    source=ROOT/'docs/specifications'/f'{stem}.md'
    converter=markdown.Markdown(extensions=['tables','fenced_code','toc'], extension_configs={'toc':{'toc_depth':'2-3'}})
    body=converter.convert(source.read_text())
    # Garder titre/légende et diagramme sur une page dédiée.
    import re
    if stem.startswith('SDD'):
        body=re.sub(r'(<h3[^>]*>Figure.*?)(?=<h3|$)',r'<section class="diagram">\1</section>',body,flags=re.S)
    first,rest=body.split('</h1>',1)
    html=f'<!doctype html><html lang="fr"><meta charset="utf-8"><base href="{source.parent.as_uri()}/"><title>{stem}</title><style>{CSS}</style>{first}</h1><p>Sommaire</p>{converter.toc}<article>{rest}</article></html>'
    (OUT/f'{stem}.html').write_text(html)
    print(OUT/f'{stem}.html')
