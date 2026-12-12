"""HTML documentaire local depuis Markdown; aucun accès réseau ni base."""
from pathlib import Path
import markdown
R=Path(__file__).resolve().parents[2]/'docs/ml_scientific';OUT=Path('/tmp/phs-ml-html');OUT.mkdir(exist_ok=True)
CSS='''
@page {size:A4; margin:18mm 14mm 18mm;}
body {font:10.5pt/1.47 'DejaVu Sans',Arial,sans-serif;color:#172554;}
h1 {font-size:26pt;line-height:1.2;color:#1E40AF;border-bottom:3px solid #0D9488;padding-bottom:16px;}
h2 {font-size:17pt;color:#1E40AF;break-after:avoid;margin-top:22px;}
h3 {font-size:12.5pt;color:#0F766E;break-after:avoid;}
h4 {font-size:11pt;break-after:avoid;color:#1E40AF;}
p,li {orphans:3;widows:3;}
a {color:#1E40AF;text-decoration:none;overflow-wrap:anywhere;}
table {border-collapse:collapse;width:100%;font-size:8pt;line-height:1.3;margin:12px 0;table-layout:auto;}
th,td {border:1px solid #CBD5E1;padding:5px;vertical-align:top;overflow-wrap:anywhere;}
th {background:#EFF6FF;} thead {display:table-header-group;} tr {break-inside:avoid;}
code {font:8.5pt 'DejaVu Sans Mono',monospace;overflow-wrap:anywhere;}
pre {white-space:pre-wrap;background:#F8FAFF;border-left:3px solid #0D9488;padding:10px;}
img {display:block;max-width:100%;max-height:230mm;object-fit:contain;margin:14px auto;break-inside:avoid;}
.chapter-break {break-before:page;}
.toc {font-size:9pt;} .toc ul {padding-left:18px;}
.cover-note {color:#475569;padding:12px;background:#F8FAFF;}
'''
source=R/'ML_SCIENTIFIC_STUDY.md';md=markdown.Markdown(extensions=['tables','fenced_code','toc'],extension_configs={'toc':{'toc_depth':'2'}});body=md.convert(source.read_text());first,rest=body.split('</h1>',1)
html=f'<!doctype html><html lang="fr"><meta charset="utf-8"><base href="{R.as_uri()}/"><title>PHS-DIA — Étude scientifique ML</title><style>{CSS}</style>{first}</h1><p class="cover-note">Édition documentaire · sources et résultats enregistrés · aucune nouvelle expérimentation<br>Développement local — aucune qualification hospitalière réelle</p><h2>Sommaire</h2>{md.toc}<main>{rest}</main></html>'
(OUT/'study.html').write_text(html);print(OUT/'study.html')
