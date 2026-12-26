import json,html
from pathlib import Path
def read(k):return json.loads(Path(k+'.json').read_text())
r=read('results')
for key,order in [('revenu',['≤ 50','50–80','80–120','120–200','> 200','Inconnu ou non positif']),('applicant_age',['<25','25-34','35-44','45-54','55-64','65-74','>74','8888','9999'])]:
    r[key]={k:r[key][k] for k in order if k in r[key]}
r['segments']={k:r['segments'][k] for k in r['revenu'] if k in r['segments']}

years=['2024','2025']
sources=[read(y) for y in years]
def n(x):return f'{int(x):,}'.replace(',',' ')
def pct(x):return f'{100*x:.2f} %'.replace('.',',')
def num(x):return f'{x:.4f}'.replace('.',',')
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def bar(x):return f'<div class="track"><div style="width:{min(x*100,100)}%"></div></div>'
labels={'1':'Conventionnel','2':'FHA','3':'VA','4':'USDA / RHS ou FSA','Male':'Homme','Female':'Femme','Joint':'Demande conjointe','Sex Not Available':'Sexe indisponible','White':'Blanc','Black or African American':'Noir ou afro-américain','Asian':'Asiatique','Race Not Available':'Catégorie indisponible','Hispanic or Latino':'Hispanique ou latino','Not Hispanic or Latino':'Non hispanique ou latino','Ethnicity Not Available':'Origine indisponible','8888':'Âge indisponible','9999':'Sans objet'}
def label(k):return html.escape(labels.get(k,k))
def series(key):
    g=r[key]
    return table('Groupe|Demandes|Refus|Taux|Part refusée',[[label(k),n(i),n(j),pct(p),bar(p)] for k,(i,j,p) in g.items()])
def audit(col):
    return table('Groupe|Effectif|Observé|Prédit moyen|Faux positifs|Faux négatifs',[[label(k),n(row[0]),*map(pct,row[1:])] for k,row in r['audit'][col].items()])
names={'1':'Endettement rapporté au revenu','2':'Historique professionnel','3':'Historique de crédit','4':'Garantie','5':'Apport ou trésorerie insuffisants','6':'Informations invérifiables','7':'Dossier de crédit incomplet','8':'Assurance hypothécaire refusée','9':'Autre','10':'Sans objet','1111':'Exemption'}
mots=sorted(r['motifs'].items(),key=lambda x:-x[1])
def decision(src):return sum(src['actions'][str(i)] for i in [1,2,3])
rates=[s['actions']['3']/decision(s) for s in sources]
change=(rates[1]-rates[0])*100
a,b=sources
tn,fp=r['matrix'][0]
fn,tp=r['matrix'][1]
ratio=list(r['ratio'])
matrix=table('Revenu / multiple|'+'|'.join(ratio),[[label(k)]+[f'<span class="heat" style="background:rgba(30,170,135,{min(g[t][2]*2.5,.75)})" title="{n(g[t][0])} demandes">{pct(g[t][2])}</span>' if t in g else '—' for t in ratio] for k,g in r['segments'].items() if g])
models=table('Modèle|AUC ROC ↑|Précision moyenne ↑|Brier ↓',[[k,*map(num,v)] for k,v in r['models'].items()])
flow=table('Périmètre|2024|2025',[[title,*[n(fn1(s)) for s in sources]] for title,fn1 in [('Lignes nationales',lambda s:s['total']),('Achats ciblés avant filtre de décision',lambda s:sum(s['actions'].values())),('Décisions retenues',decision),('Dont refus',lambda s:s['actions']['3']),('Dossiers tirés au sort',lambda s:s['sample'])]]+[['Revenu et montant positifs',*map(n,r['sample'][:2])]])
reason=table('Premier motif déclaré|Nombre|Part des refus',[[names.get(k,k),n(i),pct(i/sum(r['motifs'].values()))] for k,i in mots])
cal=table('Groupe de score|Dossiers|Prévu|Observé|Écart observé − prévu (points)',[[i+1,n(c),pct(p),pct(q),f'{100*(q-p):+.2f}'] for i,(c,p,q) in enumerate(r['cal'])])
style="""body{font:17px/1.58 system-ui;color:#0b1640;margin:0 auto;max-width:980px;padding:3%}header{background:#0b1640;color:white;padding:5%;border-top:6px solid #3ddc97}small{color:#62efba;letter-spacing:1px}h1{font-size:clamp(32px,5vw,56px);line-height:1.08;max-width:780px}h2{font-size:28px;line-height:1.25;color:#2541b2;margin-top:2em}h3{margin-top:1.7em}nav,.cards{display:flex;flex-wrap:wrap;gap:14px;margin:20px 0}.cards div{flex:1;background:#edf3ff;padding:18px;min-width:170px}.cards strong{display:block;font-size:30px}a{color:#2541b2}table{width:100%;border-collapse:collapse;font-size:15px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:10px;border-bottom:1px solid #dfe5f1;white-space:nowrap}th:first-child,td:first-child{text-align:left;white-space:normal}th{background:#eef2fa}tr:hover{background:#f0fffa}.scroll{overflow:auto}summary{cursor:pointer;padding:12px;background:#eef2fa;font-weight:bold}details{margin:10px 0}.track{background:#e5e9f4;min-width:92px}.track div{height:12px;background:#2541b2}.heat{display:block;padding:9px}aside{padding:18px;background:#e6fff5;border-left:4px solid #20956e}footer{margin-top:44px;font-size:15px;border-top:2px solid #0b1640}button{padding:9px 16px;background:#2541b2;color:white;border:0;cursor:pointer}@media print{button,nav{display:none}table{font-size:11px}tr{break-inside:avoid}}"""
s=f"""<!doctype html><html lang="fr"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Crédit immobilier • Axel Loukou</title><style>{style}</style>
<header><small>AXEL LOUKOU　 /　 BANQUE　 /　 ÉTATS-UNIS</small><h1>Crédit immobilier : quelles demandes sont refusées ?</h1>Décisions déclarées dans les fichiers HMDA • 2024 et 2025</header>
<nav><a href="#base">Périmètre</a><a href="#profils">Profils</a><a href="#motifs">Motifs</a><a href="#test">Modèles</a><a href="#audit">Disparités</a><a href="#actions">Recommandations</a><button onclick="for(const d of document.querySelectorAll('details'))d.open=true">Déplier les tableaux</button></nav>
<section class="cards"><div><strong>{n(decision(b))}</strong>décisions en 2025</div><div><strong>{pct(rates[1])}</strong>de refus en 2025</div><div><strong>{change:+.2f} pt</strong>par rapport à 2024</div></section>
<p>En 2025, les établissements déclarent {n(b['actions']['3'])} refus sur le périmètre retenu. La proportion recule par rapport aux {pct(rates[0])} de 2024 malgré une hausse du nombre de décisions. L’évolution peut refléter un changement de clientèle ou de produits.</p>
<aside>Cette étude mesure les décisions passées des prêteurs américains. Elle ne contient aucune observation du remboursement futur. Elle ne permet donc pas d’estimer une probabilité de défaut ni de décider d’un octroi individuel.</aside>
<h2 id="base">01　De la demande à la décision</h2>
<p>Achat d’une résidence principale avec garantie de premier rang. Les prêts accordés et conclus (1) et les offres approuvées mais non acceptées (2) sont comparés aux refus (3). Les retraits, dossiers fermés pour incomplétude, rachats de prêts et préapprobations (4 à 8) restent hors du calcul. Une ligne représente un dossier, pas nécessairement une personne unique.</p>
{flow}
<p>Les taux annuels portent sur toutes les décisions retenues. Les analyses suivantes utilisent un tirage indépendant à 8 % par année, sans stratification par résultat. Les revenus nuls, négatifs ou absents restent dans les descriptions et sont exclus du modèle, comme les montants non positifs. Les médianes limitent l’influence des valeurs extrêmes.</p>
<h2 id="profils">02　Revenus, montants et profils</h2>
<p>Dans l’échantillon 2025, le revenu annuel médian positif est de {n(r['2025']['income']*1000)} $ et le montant médian de {n(r['2025']['amount'])} $. Les montants publics sont regroupés par tranches par le diffuseur.</p>
<aside><strong>Le type de logement change la lecture des résultats.</strong> Pour les habitations de une à quatre unités, le taux de refus atteint 55,64 % sur les logements préfabriqués (32 104 demandes) et 8,91 % sur ceux construits sur site (260 022 demandes). Avant d’attribuer un écart au revenu, il faut comparer des biens et des financements similaires. Ces deux catégories concentrent presque tout l’échantillon.</aside>
<h3>Revenu annuel en milliers de dollars</h3>{series('revenu')}
<h3>Montant demandé en milliers de dollars</h3>{series('montant')}
<h3>Comment lire la charge du financement ?</h3>
Le multiple divise le capital demandé par le revenu annuel. Un prêt de 300 000 $ pour 75 000 $ de revenus donne 4. Ce ratio ne mesure pas les mensualités ni les autres dettes. Le tableau croise le revenu en milliers de dollars et ce multiple. Plus la couleur est soutenue, plus les refus sont fréquents. Survolez chaque cellule pour connaître son effectif.
{matrix}
<p>Les bornes supérieures sont incluses. Un tiret indique moins de 100 dossiers ou une cellule vide. Les comparaisons entre produits ne corrigent pas les différences de clientèle.</p>
{''.join(f'<details><summary>{title}</summary>{series(key)}</details>' for key,title in [('ratio','Multiple du revenu'),('applicant_age','Âge du demandeur'),('loan_type','Type de financement'),('derived_dwelling_category','Catégorie du logement')])}
<h2 id="motifs">03　Quels motifs les prêteurs déclarent-ils ?</h2>
<p>Le motif le plus fréquent dans le premier champ est « {names.get(mots[0][0])} ». Une demande peut cumuler plusieurs raisons. Seul le premier motif est compté et les exemptions restent au dénominateur.</p>{reason}
<h2 id="test">04　Peut-on retrouver les décisions de 2025 ?</h2>
<p>Entraînement sur 2024, test sur 2025. Les modèles utilisent les logarithmes du revenu, du montant et du multiple, ainsi que le type de financement et le logement. Le taux historique 2024 sert de référence. Ni motif de refus, ni taux accordé, ni information démographique ne sont utilisés. Le ratio de dette mensuelle est exclu car sa disponibilité peut dépendre de l’instruction.</p>
{models}
<p>L’AUC mesure le classement des dossiers. La précision moyenne résume la détection des refus sur plusieurs seuils. Le Brier mesure l’erreur quadratique des probabilités. La référence attribue le même score à tous.</p>
<p>Le boosting classe mieux les dossiers que la régression logistique sur ce test. Sa performance globale peut notamment refléter la distinction entre types de logement. Elle ne garantit pas la même qualité au sein de chaque catégorie.</p>
<h3>Test de détection sur les dossiers historiques</h3>
Le seuil de {pct(r['threshold'])} correspond au 90ᵉ percentile des scores d’un sous-échantillon de validation 2024 de 20 %. Après réentraînement du boosting sur 2024, ce seuil fixe repère {pct(tp/(tp+fn))} des refus de 2025. Parmi les dossiers signalés, {pct(tp/(tp+fp))} sont effectivement refusés.
{table('Décision réelle|Non signalé|Signalé',[['Accord',n(tn),n(fp)],['Refus',n(fn),n(tp)]])}
<details><summary>Calibration du boosting, du score faible au score élevé</summary>{cal}</details>
<h2 id="audit">05　Les erreurs diffèrent-elles selon les groupes ?</h2>
<p>Les catégories déclarées dans HMDA servent uniquement à cet audit. Le taux de faux positifs est calculé parmi les accords et celui de faux négatifs parmi les refus. Le tableau d’audit utilise uniquement les dossiers modélisables avec au moins 1 000 observations et 100 cas de chaque classe par groupe. Les taux descriptifs incluent aussi les revenus manquants.</p>
{''.join(f'<details open><summary>{title}</summary>{audit(key)}<details><summary>Taux bruts avant exclusions du modèle</summary>{series(key)}</details></details>' for key,title in [('derived_sex','Sexe déclaré'),('derived_ethnicity','Origine hispanique ou latino'),('derived_race','Catégories raciales du fichier américain')])}
<aside>Parmi les dossiers modélisables de la catégorie « Black or African American », le taux observé atteint 26,24 % contre 19,55 % prévu en moyenne. Cette sous-estimation de 6,69 points justifie de contrôler séparément la calibration dans chaque groupe.</aside><p>Les écarts bruts ne prouvent ni discrimination ni équité. Les antécédents de crédit, l’apport et les politiques des prêteurs ne sont pas contrôlés. Des variables financières peuvent reproduire indirectement des disparités. Les données ne permettent pas d’identifier les demandes multiples d’un même emprunteur.</p>
<h2 id="actions">06　Recommandations pour une équipe bancaire</h2>
<ol><li>Examiner un échantillon de refus par motif et par produit. Vérifier si plusieurs motifs sont correctement documentés.</li><li>Suivre les revenus non renseignés et les écarts de calibration à chaque millésime avant de comparer des portefeuilles.</li><li>Faire examiner les faux positifs par segment et par établissement. Réserver le modèle à l’analyse rétrospective des décisions.</li></ol>
<footer><p>Axel Loukou • Credit Risk Analytics • <a href="https://github.com/aayloukou/credit-risk-analytics">Code Python et contrôles</a></p>Sources publiques FFIEC / CFPB • <a href="https://ffiec.cfpb.gov/data-publication/snapshot-national-loan-level-dataset/2024">2024</a> · <a href="https://ffiec.cfpb.gov/data-publication/snapshot-national-loan-level-dataset/2025">2025</a> · <a href="https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields/">Dictionnaire LAR</a></footer></html>"""
s=s.replace('-0.48 pt','−0,48 pt')
Path('docs').mkdir(exist_ok=True)
Path('docs/index.html').write_text(s,encoding='utf-8')

from comparison import publish
publish()
