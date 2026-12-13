"""Guide utilisateur -> HTML local. Réutilise la CSS documentaire sans exécuter le rendu ML."""
import ast
from pathlib import Path
import re
import markdown

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / 'docs'
OUT = Path('/tmp/phs-user-docs-html')
OUT.mkdir(exist_ok=True)
module = ast.parse((ROOT / 'tools/ml_docs/render.py').read_text())
css = next(ast.literal_eval(node.value) for node in module.body
           if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'CSS' for t in node.targets))
css += '''
figure {margin:14px 0;break-inside:avoid;}
figure img {max-height:155mm;}
figcaption {font-size:8.8pt;line-height:1.4;color:#475569;margin-top:6px;}
.cover-note {border-left:4px solid #0D9488;}
.toc {padding-bottom:12px;border-bottom:1px solid #CBD5E1;}
'''
source = DOCS / 'GUIDE_UTILISATEUR.md'
converter = markdown.Markdown(extensions=['tables', 'fenced_code', 'toc'],
                              extension_configs={'toc': {'toc_depth': '2'}})
body = converter.convert(source.read_text())
# Regrouper les seules captures effectivement existantes et leurs légendes.
body = re.sub(r'<p>(<img[^>]+>)</p>\s*<p><em>(Figure[^<]+)</em></p>',
              r'<figure>\1<figcaption>\2</figcaption></figure>', body)
heading, content = body.split('</h1>', 1)
html = f'''<!doctype html><html lang="fr"><meta charset="utf-8">
<base href="{DOCS.as_uri()}/"><title>PHS-DIA — Guide utilisateur</title>
<style>{css}</style>{heading}</h1>
<p class="cover-note">Guide des quatre rôles · Lot8D · 13 décembre 2026<br>
Développement local — données fictives — aucune qualification hospitalière réelle</p>
<h2>Sommaire</h2>{converter.toc}<main>{content}</main></html>'''
(OUT / 'GUIDE_UTILISATEUR.html').write_text(html)
print(OUT / 'GUIDE_UTILISATEUR.html')
