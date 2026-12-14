"""Contrôle éditorial local : aucune API, opération Docker, inférence ou métrique recalculée."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import ast
import json
import re
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[2]
BASE = 'fefd429'
OUT = ROOT / 'docs/release/editorial_validation.json'
errors = []
counts = {}

def require(condition, message):
    if not condition:
        errors.append(message)

def git(*args, cwd=ROOT):
    return subprocess.check_output(['git', *args], cwd=cwd)

def original(name):
    return git('show', BASE + ':' + name)

names = git('ls-tree', '-r', '--name-only', BASE).decode().splitlines()
current = set(filter(None, git('ls-files', '-z').decode().split('\0')))
current.update(filter(None, git('ls-files', '--others', '--exclude-standard', '-z').decode().split('\0')))
current = sorted(n for n in current if (ROOT / n).is_file())
removed = {'AGENTS.md', 'LOT7B_CHECKPOINT.md', 'LOT8_CHECKPOINT.md'}
actual_removed = {n for n in names if not (ROOT / n).exists()}
require(actual_removed == removed, 'Retraits différents des trois fichiers de pilotage autorisés')
allowed_prefixes = ('docs/', 'tools/docs/', 'tools/ml_docs/', 'tools/release/', 'tools/user_docs/')
changed = []
for n in names:
    p = ROOT / n
    if n in removed:
        continue
    if p.read_bytes() != original(n):
        changed.append(n)
        require(n == 'README.md' or n.startswith(allowed_prefixes), 'Changement hors périmètre : ' + n)
counts['initial_tracked_files'] = len(names)
counts['removed_agent_files'] = len(actual_removed)
counts['changed_existing_files'] = len(changed)
# Code applicatif, tests, configurations, UML, figures et notebooks : octets inchangés.
protected = [n for n in names if n.startswith(('frontend/', 'backend/', 'infra/', '.github/'))
             or n == 'compose.yaml' or n.endswith(('.ipynb', '.puml', '.iuml', '.svg', '.png', '.csv'))]
for n in protected:
    require((ROOT / n).read_bytes() == original(n), 'Fichier protégé modifié : ' + n)
counts['protected_files_identical'] = len(protected)
counts['notebooks_identical'] = sum(n.endswith('.ipynb') for n in protected)
# Les JSON scientifiques et tables numériques historiques ne sont pas réécrits.
science = ROOT / 'docs/ml_scientific'
manifest = json.loads((science / 'evidence_manifest.json').read_text())
require((science / 'evidence_manifest.json').read_bytes() == original('docs/ml_scientific/evidence_manifest.json'), 'Manifeste original modifié')
ledger = json.loads((science / 'editorial_provenance.json').read_text())
revisions = {r['snapshot']: r for r in ledger['revisions']}

def scientific_text(text):
    text = text.split('\n\n> Note de diffusion :')[0]
    text = re.sub(r' \(`[^`]+`, CSV local non livré\)', '', text)
    return re.sub(r'!?\[([^\]]*)\]\([^)]+\)', r'\1', text)

for e in manifest:
    name = 'docs/ml_scientific/' + e['snapshot']
    before, after = original(name), (ROOT / name).read_bytes()
    require(sha256(before).hexdigest() == e['sha256'] and len(before) == e['bytes'], 'Origine de preuve incohérente : ' + name)
    if e['snapshot'] in revisions:
        r = revisions[e['snapshot']]
        require(name.endswith('.md'), 'Révision scientifique hors Markdown : ' + name)
        require(sha256(after).hexdigest() == r['editorial_sha256'] and len(after) == r['editorial_bytes'], 'Empreinte éditoriale : ' + name)
        require(r['original_sha256'] == e['sha256'], 'Empreinte originale du registre : ' + name)
        # Tokens numériques du corps, hors destinations de liens et annotation de diffusion.
        pattern = r'\d+(?:[.,]\d+)*'
        require(re.findall(pattern, scientific_text(before.decode())) == re.findall(pattern, scientific_text(after.decode())), 'Valeurs numériques documentaires modifiées : ' + name)
    else:
        require(before == after, 'Preuve scientifique non déclarée modifiée : ' + name)
for n in names:
    if n.startswith('docs/ml_scientific/tables/') and n.endswith(('.csv', '.json')):
        require((ROOT / n).read_bytes() == original(n), 'Table scientifique modifiée : ' + n)
for e in ledger['supplements']:
    b = (science / e['path']).read_bytes()
    require(b == git('show', e['commit'] + ':' + e['source']), 'Complément différent de sa source Git')
    require(sha256(b).hexdigest() == e['sha256'] and e['executed'] is False, 'Provenance du complément')
counts['original_scientific_entries'] = len(manifest)
counts['editorial_markdown_revisions'] = len(revisions)
counts['supplements_recovered_without_execution'] = len(ledger['supplements'])
# Archive privée : contrôle facultatif à la reproduction sur un autre poste.
archive = Path.home() / 'PHS-DIA-recovery/editorial-fefd429-20261214'
if archive.exists():
    meta = json.loads((archive / 'MANIFEST.json').read_text())
    require(archive.stat().st_mode & 0o777 == 0o700, 'Permissions du répertoire archive')
    for name, e in meta['files'].items():
        p = archive / name
        require(p.stat().st_mode & 0o777 == 0o600, 'Permissions de fichier archivé')
        require(sha256(p.read_bytes()).hexdigest() == e['sha256'], 'Archive corrompue : ' + name)
    with tarfile.open(archive / 'tracked-fefd429.tar') as tar:
        for name in removed:
            require(tar.extractfile(name).read() == original(name) == (archive / name).read_bytes(), 'Original archivé différent : ' + name)
    counts['private_archive_verified'] = True
else:
    counts['private_archive_verified'] = 'Archive non distribuée; vérifier sur le poste dépositaire'
# Les sources des six PDF sont consultées; seuls trois PDF ont été réédités.
pdf_results = {}
for n in names:
    if not n.endswith('.pdf'):
        continue
    p = ROOT / n
    text = subprocess.check_output(['pdftotext', '-layout', str(p), '-'], text=True)
    info = subprocess.check_output(['pdfinfo', str(p)], text=True)
    pages = int(re.search(r'^Pages:\s+(\d+)', info, re.M)[1])
    require('\ufffd' not in text, 'Caractère illisible PDF : ' + n)
    require(not re.search(r'codex|chatgpt|crédits|AGENTS\.md|CHECKPOINT\.md', text, re.I), 'Mention de pilotage PDF : ' + n)
    if n.endswith('v1.0.pdf') or n == 'docs/ml_scientific/ML_SCIENTIFIC_STUDY.pdf':
        require(p.read_bytes() == original(n), 'PDF de référence modifié : ' + n)
    pdf_results[n] = {'pages': pages, 'bytes': p.stat().st_size, 'sha256': sha256(p.read_bytes()).hexdigest(), 'regenerated': p.read_bytes() != original(n)}
counts['pdfs'] = pdf_results
# Aucun secret complet : comparaison locale sans afficher les valeurs.
secrets = []
env = Path('/home/monol/Projets/PHS-DIA/.env')
if env.exists():
    for line in env.read_text().splitlines():
        if '=' not in line or line.lstrip().startswith('#'):
            continue
        k, v = line.split('=', 1)
        v = v.strip().strip('\"\'')
        if re.search(r'PASSWORD|SECRET|TOKEN|PRIVATE', k, re.I) and len(v) >= 8:
            secrets.append(v)
scanned = 0
for n in current:
    p = ROOT / n
    if p.suffix not in {'.md', '.json', '.csv', '.py', '.ts', '.tsx', '.mjs', '.ipynb', '.puml', '.iuml', '.svg', '.yaml', '.yml', '.html', '.txt', '.toml', '.ini', '.pdf'}:
        continue
    if p.suffix == '.pdf':
        s = subprocess.check_output(['pdftotext', str(p), '-'], text=True)
    else:
        s = p.read_text()
    scanned += 1
    require(not any(value in s for value in secrets), 'Correspondance secrète locale : ' + n)
    require(not re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----', s), 'Clé privée : ' + n)
    require(not re.search(r'eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}', s), 'JWT complet : ' + n)
counts['secret_checked_files'] = scanned
counts['known_secret_values_compared'] = len(secrets)
# Syntaxe des outils modifiés seulement, sans exécution de leurs traitements historiques.
for n in changed:
    if n.startswith('tools/') and n.endswith('.py'):
        ast.parse((ROOT / n).read_text(), filename=n)
ast.parse(Path(__file__).read_text())
# Relevé privé initial : ne rien écrire dans le worktree expérimental.
baseline_path = Path('/tmp/editorial_baseline.json')
if baseline_path.exists():
    baseline = json.loads(baseline_path.read_text())
    exp = Path('/home/monol/Projets/PHS-DIA')
    untracked = set(filter(None, git('ls-files', '--others', '--exclude-standard', '-z', cwd=exp).decode().split('\0')))
    require(untracked == set(baseline['experimental_untracked']), 'Liste des non-suivis expérimentaux modifiée')
    for n, h in baseline['experimental_untracked'].items():
        require(sha256((exp / n).read_bytes()).hexdigest() == h, 'Non-suivi expérimental modifié : ' + n)
    refs = git('for-each-ref', '--format=%(refname) %(objectname)', 'refs/heads').decode()
    old_refs = dict(line.split(' ', 1) for line in baseline['refs'].splitlines())
    new_refs = dict(line.split(' ', 1) for line in refs.splitlines())
    for ref, h in old_refs.items():
        if ref != 'refs/heads/feat/application-finalization':
            require(new_refs.get(ref) == h, 'Référence de branche modifiée : ' + ref)
    counts['experimental_untracked_preserved'] = len(untracked)
else:
    counts['experimental_untracked_preserved'] = 'Baseline privée absente; comparaison différentielle non rejouée'
# Liens dans une preuve distincte; les résultats historiques ne sont pas écrasés.
link_path = ROOT / 'docs/release/editorial_link_audit.json'
if link_path.exists():
    links = json.loads(link_path.read_text())
    require(not links['missing'] and not links['bad_anchors'], 'Liens/ancres manquants dans le dernier contrôle')
    counts['local_links'] = links['local_links']
else:
    require(False, 'Contrôle des liens absent')
result = {'date': '2026-12-14', 'baseline_commit': BASE, 'checks': counts, 'errors': errors,
          'limitations': ['Aucun contrôle applicatif, Docker ou entraînement exécuté', 'Aucune métrique scientifique recalculée', 'Liens externes non balayés', 'Rapport frontend initial non retrouvé', 'Historique Git conservé; noms de preuves historiques maintenus pour la provenance']}
OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'checks': {k: v for k, v in counts.items() if k != 'pdfs'}, 'pdf_pages': {n: v['pages'] for n, v in pdf_results.items()}, 'errors': errors}, ensure_ascii=False, indent=2))
raise SystemExit(bool(errors))
