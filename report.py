from pathlib import Path
from html import escape
import json

def pct(x):
    return '—' if x is None else f'{100*x:.2f}%'


def threshold_explorer(r):
    """Explore saved threshold diagnostics; the validated policy never changes."""
    values = [{"t": v["t"], "validation": v, "test": u}
              for v, u in zip(r["validation"], r["test"])]
    options = ''.join(
        '<option value="' + str(i) + '"' +
        (' selected' if item["t"] == r["threshold"] else '') + '>' +
        f'{item["t"]:.2f}' + (' (locked policy)' if item["t"] == r["threshold"] else '') + '</option>'
        for i, item in enumerate(values)
    )
    payload = json.dumps({"locked": r["threshold"], "rows": values,
                          "valTotal": r["sizes"][1], "testTotal": r["sizes"][2]})
    return """<div class="explore"><style>
.explore{margin:30px 0;background:#eaf6f2;border:1px solid #c9e5d9;border-radius:16px;padding:clamp(12px,3vw,24px)}
.explore h2{margin:0}.explore label{display:inline-block;font-weight:700;margin:12px 0 5px}
.explore select{font:inherit;font-weight:650;color:#122e38;background:white;border:1px solid #799d91;border-radius:8px;padding:9px 12px;width:min(100%,280px)}
.explore select:focus-visible{outline:3px solid #08715e;outline-offset:2px}
.explore .explore-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:18px 0}
.explore .split-card{background:white;border-radius:10px;padding:clamp(10px,2vw,16px)}
.explore .split-card h3{font-size:14px;line-height:1.25;letter-spacing:.3px;margin:0 0 12px;color:#122e38}
.explore .split-card dl{margin:0}.explore .split-card dt{font-size:13px;margin-top:9px;color:#37565b}
.explore .split-card dd{font:24px/1.2 Georgia;color:#08715e;margin:0 0 5px;font-variant-numeric:tabular-nums}
.explore .track{height:8px;background:#dde8e4;border-radius:12px;overflow:hidden;margin-bottom:12px}
.explore .fill{height:100%;background:#08715e;transition:width .15s ease;border-radius:12px}
.explore .split-card.test .fill{background:#365e8b}
.explore .explore-status{background:#fff;border-radius:8px;padding:12px;margin:0}
@media(max-width:475px){.explore .explore-grid{grid-template-columns:1fr}.explore select{width:100%}}
@media(prefers-reduced-motion:reduce){.explore .fill{transition:none}}
</style><small style="color:#08715e">INTERACTIVE / DIAGNOSTICS</small><h2>Explore the routing trade-off</h2>
<p>Choose any score cutoff to see the saved May and June outcomes side by side. The June results are diagnostic only; the policy was selected on May and stays locked.</p>
<label for="cutoff">Minimum score</label><br><select id="cutoff">""" + options + """</select>
<div class="explore-grid" aria-live="polite" aria-atomic="true">
<div class="split-card"><h3>May · Validation</h3><dl><dt>Coverage</dt><dd id="mayCoverage"></dd><dd class="track" aria-hidden="true"><div id="mayFill" class="fill"></div></dd><dt>Correct among automatic</dt><dd id="mayPrecision"></dd><dt>Wrong automatic</dt><dd id="mayWrong"></dd><dt>Review required</dt><dd id="mayReview"></dd></dl></div>
<div class="split-card test"><h3>June · Held-out test</h3><dl><dt>Coverage</dt><dd id="junCoverage"></dd><dd class="track" aria-hidden="true"><div id="junFill" class="fill"></div></dd><dt>Correct among automatic</dt><dd id="junPrecision"></dd><dt>Wrong automatic</dt><dd id="junWrong"></dd><dt>Review required</dt><dd id="junReview"></dd></dl></div></div>
<p class="explore-status" id="cutoff-status" role="status"></p>
<noscript><p>JavaScript is disabled. The complete comparison table below remains available.</p></noscript>
<script type="application/json" id="threshold-data">""" + payload + """</script>
<script>(function(){
"use strict";
const data=JSON.parse(document.getElementById("threshold-data").textContent);
const select=document.getElementById("cutoff");
const pct=v=>v===null?"—":(100*v).toFixed(2)+"%";
const numeric=n=>n.toLocaleString("en-US");
function panel(prefix,r,total){
 document.getElementById(prefix+"Coverage").textContent=pct(r.coverage);
 document.getElementById(prefix+"Fill").style.width=(100*r.coverage)+"%";
 document.getElementById(prefix+"Precision").textContent=pct(r.precision);
 document.getElementById(prefix+"Wrong").textContent=numeric(r.wrong);
 document.getElementById(prefix+"Review").textContent=numeric(total-r.n);
}
function update(){
 const row=data.rows[Number(select.value)];
 panel("may",row.validation,data.valTotal);
 panel("jun",row.test,data.testTotal);
 const eligible=row.validation.n>=100 && row.validation.precision!==null && row.validation.precision>=.90;
 const comparison=eligible?"meets":"does not meet";
 document.getElementById("cutoff-status").textContent=(row.t===data.locked?"Locked May policy. ":"Diagnostic cutoff only. ")+"This cutoff "+comparison+" the May acceptance rule (≥100 automatic cases and ≥90% correct). The locked policy remains "+data.locked.toFixed(2)+".";
}
select.addEventListener("change",update);
update();
})();</script></div>"""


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
<p><b>Hold deployment.</b> May reached {v['precision']:.2%} against a 90% target. June reached {a['precision']:.2%} (95% Wilson interval {pct(a['interval'][0])}–{pct(a['interval'][1])}). Inspect small queues before relying on this average. Keep people in the loop.</p>{threshold_explorer(r)}<h2>02 / Where to draw the line</h2>Maximize validation coverage with ≥90% correct and ≥100 automatic decisions. Highlight marks the locked choice. Other test rows are diagnostic only.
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
