from pathlib import Path
from html import escape
import json

def pct(x):
    return '—' if x is None else f'{100*x:.2f}%'

def render(r):
    a=r['selected']
    n=r['sizes'][2]
    def row(*cells):
        return '<tr>'+''.join(f'<td>{escape(str(c))}</td>' for c in cells)+'</tr>'
    def bar(x):
        return f'<div style="width:{x*100}%;background:#40c4a6;height:10px;border-radius:6px"></div>'
    mirror=json.loads(Path('mirror.json').read_text())
    v=next(x for x in r['validation'] if x['t']==r['threshold'])
    html=f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Smart Complaint Router • Field report</title>
<style>
*{{box-sizing:border-box}}body{{background:#f6f4ec;color:#122e38;margin:auto;max-width:1040px;padding:4%;font:16px/1.55 system-ui}}header{{background:#102e38;color:white;border-radius:22px;padding:5%}}h1{{font:normal clamp(36px,6vw,68px)/1.05 Georgia;margin:24px 0}}small{{font:bold 12px monospace;letter-spacing:1.4px;color:#66e2c2}}section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin:22px 0}}article,main{{background:white;padding:20px;border-radius:16px}}strong{{display:block;font:36px Georgia;color:#08715e}}h2{{letter-spacing:-.7px;font-size:24px}}table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}td,th{{padding:10px 6px;text-align:right;border-bottom:1px solid #ddd}}td:first-child,th:first-child{{text-align:left}}.wrap{{overflow-x:auto}}.wrap table{{min-width:590px}}tr.pick{{background:#d6f6e7}}footer{{margin:30px 0}}b{{color:#a03b14}}summary{{cursor:pointer;font-weight:bold}}@media(max-width:500px){{body{{font-size:14px}}section{{grid-template-columns:1fr 1fr}}article,main{{padding:12px}}strong{{font-size:29px}}}}
</style><header><small>YOJAK CHOUBISA / OFFICIAL SOURCE EDITION</small><h1>Smart Complaint Router</h1>How many complaints could skip manual triage? June 2023 · Nine CFPB products · Official CFPB archive · Export 4.</header>
<section><article><strong>{n:,}</strong>Newer complaints</article><article><strong>{r['model']['macro']:.3f}</strong>Full macro F1</article><article><strong>{pct(a['coverage'])}</strong>Auto-routed</article><article><strong>{pct(a['precision'])}</strong>Correct among auto</article></section>
<main><small style="color:#08715e">01 / DECISION</small><h2>{n-a['n']:,} for review · {a['wrong']:,} wrong automatic routes</h2>
{bar(a['coverage'])}<p>Green shows the {a['n']:,} automatic decisions at score ≥ {r['threshold']:.2f}. The rest require review. Human outcomes are unknown.</p>
<p>TF–IDF + logistic regression scored {pct(r['model']['accuracy'])} accuracy across all cases. Always predicting the training majority yielded {pct(r['baseline']['accuracy'])} accuracy and {r['baseline']['macro']:.3f} macro F1.</p>
<p><b>Hold deployment.</b> May reached {v['precision']:.2%} against a 90% target. June reached {a['precision']:.2%} (95% Wilson interval {pct(a['interval'][0])}–{pct(a['interval'][1])}). Inspect small queues before relying on this average. Keep people in the loop.</p><h2>02 / Where to draw the line</h2>Maximize validation coverage with ≥90% correct and ≥100 automatic decisions. Highlight marks the locked choice. Other test rows are diagnostic only.
<div class=wrap><table><tr><th>Score ≥</th><th>Val. correct %</th><th>Test coverage</th><th>Test correct %¹</th><th>Wrong</th></tr>"""
    for v,u in zip(r['validation'],r['test']):
        html+=row(u['t'],pct(v['precision']),pct(u['coverage']),pct(u['precision']),u['wrong']).replace('<tr>','<tr class=pick>' if u['t']==r['threshold'] else '<tr>')
    html+='</table></div><p>¹ Correct among automatic decisions in each split. A dash means no decisions.</p><h2>03 / Who gets left behind?</h2>Recall and coverage use the true product. Precision uses the destination queue. Sparse queues have uncertain estimates.<div class=wrap><table><tr><th>Product</th><th>True n</th><th>Recall</th><th>Coverage</th><th>Auto in</th><th>Precision</th><th>95% Wilson</th></tr>'
    for c,g in r['groups'].items():
        u=g['auto']
        html+=row(c,g['total'],*[pct(g[k]/g['total']) if g['total'] else '—' for k in ['hits','sent']],u['n'],pct(u['precision']),'–'.join(map(pct,u['interval'])) if u['interval'] else '—')
    html+='</table></div><h2>04 / Most frequent mistakes</h2>True product → predicted product, before review'
    for x,y,k in r['errors'][:5]:
        html+=f'<p><b>{k}</b> &nbsp; {escape(x)} → {escape(y)}</p>'
    html+='<h2>05 / What changed with the source?</h2><div class=wrap><table><tr><th>Run</th><th>Train</th><th>May</th><th>June</th><th>Macro F1</th><th>Cut</th><th>Coverage</th><th>Auto precision</th></tr>'
    for label,data in [('Mirror shard',mirror),('Official ZIP',r)]:
        html+=row(label,*data['sizes'],round(data['model']['macro'],4),data['threshold'],pct(data['selected']['coverage']),pct(data['selected']['precision']))
    html+='</table></div><p>Both runs use January–April 2023 for training, May for threshold selection and June for testing. Each uses its own source throughout. Different case mixes prevent attributing the change solely to more training data.</p>'
    html+='<details><summary>What this replay cannot prove</summary>Published narratives are selective and unverified. Templates can recur. Wilson ranges assume independent decisions and exclude drift and model uncertainty. A global target cannot guarantee queue safety. Pilot in shadow mode with per-queue audits.</details></main><footer>Source · CFPB Consumer Complaint Database · FOIA historical archive, Export 4 · AI-assisted analysis with OpenAI Codex · No affiliation or endorsement</footer></html>'
    Path('report.html').write_text(html,encoding='utf8')
