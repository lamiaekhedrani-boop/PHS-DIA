"""Inventaire et synthèse documentaire depuis les preuves existantes; aucun test applicatif."""
from pathlib import Path
from collections import Counter
import ast,json,re,subprocess
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/release'
def table(headers,rows):
 return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+''.join('| '+' | '.join(str(v).replace('|',' / ').replace('\n',' ') for v in row)+' |\n' for row in rows)
items=[
('Frontend connecté','frontend/src/','50ad8e1, inchangé depuis la recette; paquet0.0.0','Livré et recetté localement','React19.3.1, TS6.0.3, Vite8.3.8, keycloak-js26.2.5; pas de version semver de livraison inventée'),
('Backend modulaire','backend/app/','50ad8e1, inchangé depuis la recette','Livré et recetté localement','FastAPI0.135.1, SQLAlchemy2.0.48, Scikit-learn1.8.0; règles et autorisations conservées'),
('Docker et Nginx','compose.yaml','Révision déployée phs-dia-dev-7b2, overlay requis','Configuration/procédure livrées','Compose générique reste26.6.4; ne pas l’utiliser seul pour le permanent'),
('Overlay permanent','infra/deploy/compose.permanent.yaml','50ad8e1','Déployé selon Lot7B; non redémarré au Lot8E','Keycloak26.8.2, imagesbackend/frontend lot7b-7ee8fc9, volume externe et proxy de confiance'),
('Realm et thème Keycloak','infra/keycloak/','Thème1a6f028; serveur26.8.2 selon recette','Livré et testé en recette','Realm existant conservé; export initial ne reconfigure pas automatiquement un realm déjà importé'),
('Migrations PostgreSQL','backend/migrations/versions/','0001→0009_security_views','Appliquées/vérifiées au Lot7B','Neuf migrations; pas de migration nouvelle ni lecture de base au Lot8E'),
('Tests backend','backend/tests/','Sources50ad8e1','Disponibles; 22 tests passés au contrôle final Lot7','Certains tests font un fitting; ne pas lancer globalement sur le permanent'),
('Tests frontend/Chromium','frontend/tests/','Sources50ad8e1','11 tests passés au Lot7; parcours connectés historiques','Scénarios sous frontend/integration; pas de relance au Lot8E'),
('CI GitHub','.github/workflows/frontend-ci.yml','Workflow frontend existant','Versionné; pas de CI distante de la livraison non poussée','Aucune CI backend nouvelle revendiquée'),
('SRS initial','docs/specifications/SRS_PHS-DIA_v1.0.pdf','v1.0','Conservé intact','53 exigences initiales non effacées'),
('SDD initial','docs/specifications/SDD_PHS-DIA_v1.0.pdf','v1.0','Conservé intact','Conception historique distincte du réalisé'),
('SRS actualisé','docs/specifications/SRS_PHS-DIA_v2.0.md','v2.0, fd70300','Production documentaire acceptée','PDF34 pages et JSON sources; propositions non approuvées'),
('SDD actualisé','docs/specifications/SDD_PHS-DIA_v2.0.md','v2.0, fd70300','Production documentaire acceptée','PDF38 pages, décisions D-01..D-13/P-01..P-07'),
('UML et données','docs/design/README.md','fd70300','28 PlantUML/SVG vérifiés au Lot8B','Classes, ERD, séquences, composants, déploiement, activités/états; dictionnaire9 tables/69 colonnes'),
('Guides techniques','docs/guides/','5073aec','Six guides livrés/validés documentairement','Installation, architecture, API, sécurité, maintenance et développement/tests'),
('Utilisateur','docs/GUIDE_UTILISATEUR.md','7f507de','Guide/PDF15 pages validés au Lot8D','Quatre rôles; captures historiques identifiées'),
('ML scientifique','docs/ml_scientific/README.md','334f0d7','Dossier/PDF51 pages validés au Lot8C','Six études, 222 preuves légères, 26 notebooks archivés; aucune reproduction des entraînements'),
('Démonstration','docs/GUIDE_DEMONSTRATION.md','7f507de','Scénarios principal/secours prêts','Exécution personnelle restant à effectuer'),
('Cycle ML manuel','docs/GUIDE_ACTIVATION_ML.md','7f507de','Procédure prête; non exécutée','CSV34907 octets, projection S1 existant; aucun modèle actif permanent'),
('Décisions ouvertes','docs/DECISIONS_A_VALIDER.md','7f507de','Sept propositions en attente','Aucune acceptation automatique au Lot8E'),
('Audit initial','docs/APPLICATION_STATUS.md','Rapport10/12/2026, copie documentaire Lot8E','Original local préservé; lien de pilotage retiré de la copie avec traçabilité','Original non suivi conservé dans le worktree expérimental; pas de FRONTEND_REVIEW retrouvé'),
('Sécurité','docs/SECURITY_VALIDATION.md','Lot5, e9532d0','Preuve historique complétée par Lots6/7/7B','Restauration du checkpoint revalidée ensuite; risques résiduels maintenus'),
('Recette finale isolée','docs/FINAL_ACCEPTANCE_REPORT.md','e6471ee','Preuve historique, avant mise à jour permanente','Ne pas lire ses demandes d’autorisation comme encore ouvertes après Lot7B'),
('Recette permanente','docs/PERMANENT_DEPLOYMENT_VALIDATION.md','50ad8e1','Recette acceptée','État au12/12/2026; pas de requalification au Lot8E'),
('Sauvegarde/restauration','docs/guides/MAINTENANCE.md','5073aec, fondé Lot7B','Procédures et restauration de contrôle documentées','Sauvegardes privées horsGit; sauvegarde postmigration non restaurée lors de ce lot'),
('Suivi/traçabilité','docs/TRACABILITE.md','Lots1–8, preuves datées','Conservés; synthèse actuelle dans rapport final','Statuts locaux ne sont pas certification hospitalière'),
]
for _,path,_,_,_ in items:assert (ROOT/path).exists(),path
(OUT/'inventory.json').write_text(json.dumps([dict(deliverable=a,path=b,version=c,status=d,limit=e) for a,b,c,d,e in items],ensure_ascii=False,indent=2)+'\n')
text='# Inventaire final des livrables\n\nRéférence audit7f507de; état applicatif validé50ad8e1. Les statuts de recette sont repris des preuves, sans nouvelle exécution.\n\n'
text+=table(['Livrable','Emplacement','Version/référence','État','Limite'],[[a,f'[{b}](../../{b})',c,d,e] for a,b,c,d,e in items])
text+='\nLes rapports Lots1–4, Lot6B et validations Lot8 sont reliés dans l’[index](../README.md). Les sauvegardes sensibles et fichiers.env ne sont pas des livrables Git; seule leur procédure est fournie. Les sources Markdown/PlantUML et exports PDF/SVG sont conservés. L’absence de LICENSE à la racine laisse la licence de redistribution du code à décider avant diffusion élargie; la licence RBA/attribution est documentée séparément dans le dossier scientifique.\n'
(OUT/'INVENTORY.md').write_text(text)
req=json.loads((ROOT/'docs/specifications/v2/requirements.json').read_text());rows=[];counts=Counter()
for x in req:
 ident=x['id'];status=x['status'];counts[status]+=1
 # Choisir une preuve pertinente, tout en conservant le niveau partiel v2.
 num=int(ident[3:])
 proof='PERMANENT_DEPLOYMENT_VALIDATION.md' if num in list(range(1,12))+list(range(13,32))+[32,34,35,36,40,42,43,44,45] else 'FINAL_ACCEPTANCE_REPORT.md'
 if num in [41,50,52,53]:proof='DETECTION_ML_VALIDATION.md'
 if num==12:proof='SECURITY_VALIDATION.md'
 if num in [46,47,48,51]:proof='UI_UX_FINALIZATION.md'
 if num==49:proof='DETECTION_ML_VALIDATION.md'
 note=x['observed'] if status!='Satisfaite dans le périmètre recetté' else x['evidence']
 if ident=='EF-32':note='Collecte permanente 26.8.2 et déduplication validées Lot7B; la mention « Permanent en attente » de la fiche v2 est antérieure/incohérente avec cette preuve plus récente.'
 if ident in ['EF-50','EF-51','EF-52','EF-53']:note+='; capacité testée sur isolé, pas d’actif ni de nouveau fitting permanent.'
 if ident=='EF-45':note='Agrégats serveur/état sans actif validés; la présence v3 dans C7 était isolée.'
 row=dict(id=ident,title=x['title'],status=status,proof='docs/'+proof,observation=note)
 rows.append(row)
assert len(rows)==53 and len({r['id'] for r in rows})==53
(OUT/'functional_status.json').write_text(json.dumps(dict(counts=dict(counts),requirements=rows),ensure_ascii=False,indent=2)+'\n')
text='# Synthèse finale des exigences\n\n**Statuts repris des preuves locales, sans nouvelle recette ni conformité totale.** Les53 identifiants/énoncés v1 sont conservés. La synthèse maintient46 satisfaites dans le périmètre recetté, six partielles et un écart accepté; aucun statut n’est promu automatiquement par une clarification en attente.\n\n'
text+='## 53 exigences fonctionnelles\n\n'+table(['ID / fonctionnalité','Statut','Observation / limite','Preuve'],[[r['id']+' — '+r['title'],r['status'],r['observation'],f'[{Path(r["proof"]).stem}](../../{r["proof"]})'] for r in rows])
# Autres catégories : extraire les états explicites du SRS v2 (pas les inventer).
srs=(ROOT/'docs/specifications/SRS_PHS-DIA_v2.0.md').read_text();other=[]
for line in srs.splitlines():
 if re.match(r'^\| (?:ENF|EI|EA)-\d{2} \|',line):
  cells=[c.strip() for c in line.split('|')[1:-1]]
  if len(cells)==4:other.append(dict(id=cells[0],requirement=cells[1],priority=cells[2],status=cells[3]))
for prefix,n in [('ENF',18),('EI',16),('EA',5)]:assert len([r for r in other if r['id'].startswith(prefix+'-')])==n
(OUT/'nonfunctional_status.json').write_text(json.dumps(other,ensure_ascii=False,indent=2)+'\n')
for prefix,title in [('ENF','18 exigences non fonctionnelles'),('EI','16 exigences d’interface'),('EA','5 autres exigences')]:
 text+=f'\n## {title}\n\n'+table(['ID','Exigence initiale','État et limite repris du SRS v2'],[[r['id'],r['requirement'],r['status']] for r in other if r['id'].startswith(prefix+'-')])
text+='''
## Lecture des écarts et actualité des preuves

EF-06/P-02 : expiration refusée, renouvellement permis selon SSO; clarification initiale non acceptée. EF-08/P-04 : réconciliation durable partielle. EF-33 : refus anonymes/JWT invalides et toutes validations ne sont pas systématiquement des traces métier. EF-37/P-01 : protection contre altération ordinaire, pas garantie absolue face au DBA. EF-38 : seuil fixe ≥10/10min et sévéritéHaute acceptés, distincts du relatif SDD. EF-39 : capacité d’inférence éprouvée sur isolé, aucun actif permanent. EF-49/P-03 : état importé dérivé, pas colonne persistante.

Les preuves de recette permanente Lot7B prennent le pas pour l’état déployé sur les formulations antérieures du Lot7 ou certaines références v2. L’ancienne mention « permanent en attente » d’EF-32 est signalée ici, sans réécrire le SRS. L’autorisation documentaire ne constitue pas une approbation des sept propositions.

ENF-01/18 restent non vérifiées dans leurs conditions complètes; ENF-02/03,06/07/08,13/14 restent partielles. EI-14 n’est pas satisfaite par HTTP loopback; la restriction locale est acceptée, pas une conformité TLS. EI-11 reste partielle (OpenAPI présent, Swagger/ReDoc désactivés). EA-03 ne constitue pas une certification RGPD/HDS. Rétention/archivage automatiques non implémentés. Les résultats existants ne couvrent pas un déploiement hospitalier réel.
'''
(OUT/'CONFORMITY.md').write_text(text)
print('Inventaire',len(items),'livrables; EF',dict(counts),'autres exigences',len(other))
