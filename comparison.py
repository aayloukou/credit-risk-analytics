import json,csv,html
from pathlib import Path
r=json.loads(Path('results.json').read_text())
rows=[[f'D{j+1}',a*100,b*100,n] for j,(n,a,b) in enumerate(r['cal'])]
assert sum(x[3] for x in rows)==r['sample'][1]
gap=sum(abs(x[1]-x[2])*x[3] for x in rows)/r['sample'][1]
info=["Prévisions et refus observés|Predicted and observed denials","Probabilité estimée|Predicted probability","Refus observés|Observed denials","Décile de score|Score decile","%","D10","Les 288 017 dossiers du test 2025 sont répartis par score croissant. D10 regroupe les scores les plus élevés. Un écart positif indique une sous-estimation.|The 288,017 applications in the 2025 test set are ordered by score. D10 contains the highest scores. A positive gap means the model underestimates denials.","Contrôler la calibration avant toute analyse des écarts entre groupes. Un bon classement global peut masquer des erreurs locales.|Check calibration before comparing groups. Good overall ranking can mask local errors.","Mortgage applications in the United States","HMDA · 2024–2025","14.03%","Denial rate in 2025","Among first-lien purchases of a primary residence, lenders denied 512,213 of 3,651,957 decisions in 2025. In 2024 the rate was 14.51%. Withdrawals and incomplete files are excluded.","An 8% sample was drawn separately each year. After income and loan filters, 285,476 cases from 2024 trained the models. Gradient boosting reached a 2025 ROC AUC of 0.792 versus 0.771 for logistic regression. The chart compares average scores with denial rates within each decile.","At the study threshold, 18,246 denials were detected and 21,297 missed. Demographics were reserved for auditing. Past decisions can reflect disparities. These data do not establish repayment ability or prove discrimination.","https://ffiec.cfpb.gov/data-publication/snapshot-national-loan-level-dataset/2025","Écart absolu moyen pondéré (points)|Weighted mean absolute gap (points)"]
repo='https://github.com/aayloukou/credit-risk-analytics'
code=repo+'/blob/main/analysis.ipynb'
style="""<style>
.vtools,.vchart,.vhead,.vtext{font:16px/1.55 system-ui;box-sizing:border-box;color:#0b1640;min-width:0}
.vtools{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:0 0 16px}.vtools b{margin-right:auto;letter-spacing:2px;font-size:12px}.vtools a,.vtools button{background:#fff;color:#2541b2;font:600 14px system-ui;border:1px solid #b6c4df;padding:9px 13px;border-radius:20px;text-decoration:none;cursor:pointer;width:auto}
.vchart{background:#f3f6fc;margin:26px 0;padding:clamp(15px,4vw,36px);border-radius:16px;border:1px solid #dee5f1}
.vchart h2{margin:8px 0 12px;font:700 clamp(22px,3vw,32px)/1.2 system-ui;border:0;padding:0;color:#0b1640}
.vchart label{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:20px 0;font-weight:600}.vchart select{font:inherit;background:white;border:1px solid #7182a9;color:#0b1640;padding:8px;border-radius:7px;max-width:100%;width:auto}
.vrow{display:flex;justify-content:space-between;gap:10px;font-size:15px;margin-top:12px}.vrow b{white-space:nowrap}.vtrack{background:#dde4f1;height:14px;border-radius:8px;margin:6px 0 14px}.vtrack div{height:100%;border-radius:8px}
.vchart .vresult{background:#0b1640;color:white;padding:13px;border-radius:8px;margin:16px 0}.vchart summary{cursor:pointer;color:#2541b2;font-weight:650}.vchart table{width:100%;min-width:0;font:14px system-ui;border-collapse:collapse}.vchart td,.vchart th{padding:9px;text-align:right}.vchart th{color:white;background:#0b1640}.vchart td{border-bottom:1px solid #cfd8ec}.vchart td:first-child{text-align:left}
.vhead{background:#0b1640;color:white;padding:5%;border-top:6px solid #3ddc97}.vhead h1{font-size:clamp(32px,5vw,55px);line-height:1.09}.vhead b{color:#60efb8;font-size:32px}.vtext{margin:30px 0}.vtext a{color:#2541b2}
@media print{.vtools,nav,button:not(.chart button){display:none!important}body{max-width:none!important;margin:0!important;padding:0!important;font-size:11pt!important}*{print-color-adjust:exact;overflow:visible!important}tr,h2,.vtrack,.vresult{break-inside:avoid}h2,h3{break-after:avoid}.vchart table{font-size:9pt}.vchart td{padding:4px}}
</style>"""
script="""<script>
(()=>{
const data=DATASET, el=id=>document.getElementById('v'+id), s=el('pick'), n=x=>x.toLocaleString('LOCALE',{minimumFractionDigits:2,maximumFractionDigits:2});
function draw(){
 const [,a,b]=data[s.selectedIndex], max=Math.max(a,b,0.001);
 [a,b].forEach((v,i)=>{el('value'+i).textContent=n(v)+' UNIT';el('bar'+i).style.width=100*v/max+'%'});
 el('gap').textContent=(b>a?'+':'')+n(b-a)+' DIFF';
}
s.addEventListener('change',draw);draw();addEventListener('pageshow',()=>setTimeout(draw,0));
let closed=[];addEventListener('beforeprint',()=>{closed=[...document.querySelectorAll('details:not([open])')];closed.forEach(d=>d.open=true)});
addEventListener('afterprint',()=>closed.forEach(d=>d.open=false));
})();
</script>"""
def view(en):
 def t(a):
  return a.split('|')[-1 if en else 0]
 def fmt(a):
  return f'{a:,.2f}' if en else f'{a:,.2f}'.replace(',',' ').replace('.',',')
 title,a,b,key,unit,default,note,action,heading,source,kpi,metric,intro,method,limits,url,total=map(t,info)
 diff='points' if unit=='%' else unit
 tools=f"""<div class="vtools"><b>AXEL LOUKOU　/　02</b><a href="{code}">{t('Calculs|Calculations')}</a><a href="{'index.html' if en else 'en.html'}" {'lang="fr"' if en else 'lang="en"'}>{t('English summary|Français')}</a><button type="button" onclick="window.print()">{t('Imprimer / PDF|Print / PDF')}</button></div>"""
 opts=''.join(f'<option {"selected" if x[0]==default else ""}>{html.escape(x[0])}</option>' for x in rows)
 bars=''.join(f'<div class="vrow"><span>{label}</span><b id="vvalue{i}"></b></div><div class="vtrack"><div id="vbar{i}" style="background:{color}"></div></div>' for i,(label,color) in enumerate([(a,'#2541b2'),(b,'#008367')]))
 table=''.join(f'<tr><td>{html.escape(x[0])}</td><td>{fmt(x[1])}</td><td>{fmt(x[2])}</td><td>{fmt(x[2]-x[1])}</td></tr>' for x in rows)
 chart=f"""<div class="vchart" id="comparison"><b style="color:#2541b2;font-size:12px;letter-spacing:2px">{t('ANALYSE COMPARATIVE|COMPARATIVE ANALYSIS')}</b><h2>{title}</h2><p>{note}</p><label>{key}<select id="vpick">{opts}</select></label>{bars}
 <div class="vresult" aria-live="polite">{t('Écart entre la seconde et la première mesure|Second measure minus first')}　<b id="vgap"></b></div>
 <strong>{total}　{fmt(gap)}</strong><p>{action}</p><details><summary>{t('Toutes les valeurs|All values')} ({unit})</summary><div style="overflow:auto"><table><thead><tr><th>{key}</th><th>{a}</th><th>{b}</th><th>Δ ({diff})</th></tr></thead><tbody>{table}</tbody></table></div></details></div>"""
 return tools,chart+script.replace('DATASET',json.dumps(rows,allow_nan=False)).replace('LOCALE','en-GB' if en else 'fr-FR').replace('UNIT',unit).replace('DIFF',diff)
def publish():
 path=Path('docs/index.html')
 base=path.read_text()
 assert 'id="vpick"' not in base
 tools,chart=view(False)
 path.write_text(base.replace('<header>',style+tools+'<header>',1).replace('</nav>','</nav>'+chart,1))
 tools,chart=view(True)
 heading,source,kpi,metric,intro,method,limits,url=info[8:16]
 Path('docs/en.html').write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{heading} · Axel Loukou</title>{style}<body style="max-width:950px;margin:auto;padding:3%;font:17px/1.6 system-ui;color:#0b1640">{tools}<div class="vhead">{source}<h1>{heading}</h1><b>{kpi}</b><br>{metric}</div><div class="vtext"><h2>Key findings</h2>{intro}<h2>Study design</h2>{method}</div>{chart}<div class="vtext"><h2>Implications and limits</h2>{limits}<p><a href="index.html">Full study in French</a> · <a href="{url}">Source data</a> · <a href="{repo}">GitHub</a></p></div></body></html>""")

