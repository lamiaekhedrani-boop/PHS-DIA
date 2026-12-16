"""Prépare un login de recette depuis la copie IAM uniquement.

À exécuter dans l’image backend avec /run/permanent.env en lecture seule,
/host-tmp monté sur un répertoire privé et KC_DB_PASSWORD fourni localement.
Ne jamais utiliser cette sonde avec la base permanente.
"""
import json,os,base64,time
from pathlib import Path
import psycopg
os.umask(0o077)
def env(path):
 return dict(line.rstrip('\n').split('=',1) for line in Path(path).read_text().splitlines() if '=' in line and not line.startswith('#'))
base=env('/run/permanent.env')
kc=dict(os.environ)
name=base['PHS_ADMIN_USERNAME']
with psycopg.connect(host='127.0.0.1',port=5432,dbname='candidate_iam',user='phs_iam',password=kc['KC_DB_PASSWORD']) as db:
 with db.cursor() as cur:
  cur.execute('select current_database()')
  assert cur.fetchone()[0] == 'candidate_iam'
  cur.execute('select c.secret_data from credential c join user_entity u on u.id=c.user_id where u.username=%s and c.type=%s',(name,'otp'))
  rows=cur.fetchall()
if len(rows)!=1: raise SystemExit('Expected exactly one preserved OTP credential')
raw=json.loads(rows[0][0])['value']
# La valeur interne Keycloak est un secret UTF-8, pas son encodage Base32.
secret=base64.b32encode(raw.encode()).decode().rstrip('=')
print('OTP source UTF-8 bytes',len(raw.encode()),'base32 encoding applied',True,'clock',time.time())
out=Path('/host-tmp/7b1-e2e.env')
out.write_text(f"PHS_PUBLIC_ORIGIN=http://localhost:8080\nPHS_ADMIN_USERNAME={name}\nPHS_ADMIN_PASSWORD={base['PHS_ADMIN_PASSWORD']}\nPHS_ADMIN_TOTP={secret}\nPHS_TEST_PRESERVE_EXISTING_ADMIN=1\nPHS_TEST_BUSINESS=1\n")
out.chmod(0o600)
os.chown(out,1000,1000)
