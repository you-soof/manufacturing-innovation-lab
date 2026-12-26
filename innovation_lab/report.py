"""Dependency-free HTML dashboard; all values originate from the simulation."""
from html import escape
import json
import numpy as np

def render(data, distributions, path):
    # Histograms use shared bins so changing selection preserves comparability.
    all_values = np.concatenate([np.array(v) for k,v in distributions.items() if k!="Baseline"])
    edges=np.linspace(all_values.min(),all_values.max(),41)
    hists={k:np.histogram(v,bins=edges)[0].tolist() for k,v in distributions.items()}
    payload=json.dumps({**data,"histograms":hists,"edges":edges.tolist()}).replace("<","\\u003c")
    html="""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Manufacturing Innovation Lab — Decision brief</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f4;color:#142b2e;font:15px/1.5 system-ui,sans-serif}
main{max-width:1220px;margin:auto;padding:32px 24px}header{border-bottom:1px solid #cdd8d3;padding-bottom:24px;margin-bottom:24px}h1{font-size:clamp(28px,4vw,44px);line-height:1.1;margin:8px 0}h2{font-size:20px;margin-top:0}p{margin:8px 0}.eyebrow{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#38645e;font-weight:700}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin:20px 0}.panel{background:white;border:1px solid #d5e0dc;border-radius:12px;padding:22px;min-width:0}.metric{font-size:29px;font-weight:700;letter-spacing:-.04em}.muted{color:#59706c}.pill{display:inline-block;background:#dceee5;color:#24563f;padding:5px 10px;border-radius:24px;font-weight:700}.warning{background:#fff3d4;color:#735516}table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:right;border-bottom:1px solid #dce5e1;padding:12px 9px;white-space:nowrap}th:first-child,td:first-child{text-align:left}th{color:#59706c;font-size:12px}.scroll{overflow-x:auto}.two{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:800px){.two{grid-template-columns:1fr}}canvas{width:100%;height:230px;display:block}select{font:inherit;padding:8px 12px;border:1px solid #90aaa0;border-radius:6px;max-width:100%}footer{margin-top:24px;color:#59706c;font-size:12px}.bar{height:9px;border-radius:4px;background:#1f7b76}.stress{display:grid;grid-template-columns:155px 1fr 85px;gap:10px;align-items:center;margin:10px 0;font-size:12px}.track{background:#e5ece9;border-radius:4px}.negative{background:#be674d}
</style></head><body><main><header><div class="eyebrow">Independent engineering study / synthetic scenario</div><h1>Packaging innovation portfolio</h1><p class="muted">Decision support for early-stage technology selection: operational performance, uncertainty, economics and stage-gate readiness.</p></header>
<section class="panel"><div class="eyebrow">Screening recommendation</div><h2 id="pilot"></h2><p id="reason"></p><span class="pill warning">Illustrative only — not a measured plant result</span></section>
<div class="grid" id="metrics"></div>
<section class="panel"><h2>Concept comparison</h2><p class="muted">Five-year discounted incremental value relative to no intervention. P10–P90 are simulated quantiles, not confidence intervals. The CAPEX ceiling is the indicative quoted cost compatible with ≥65% positive NPV, holding all other assumptions fixed.</p><div class="scroll"><table><thead><tr><th>Concept</th><th>CAPEX €</th><th>Median NPV €</th><th>P(NPV&gt;0)</th><th>Energy intensity ↓</th><th>Reject rate ↓ pp</th><th>65% NPV CAPEX ceiling €</th><th>Readiness</th><th>Gate</th></tr></thead><tbody id="rows"></tbody></table></div></section>
<div class="two" style="margin-top:16px"><section class="panel"><h2>Uncertainty distribution</h2><label for="concept">Concept </label><select id="concept"></select><p class="muted" id="range"></p><canvas id="chart" aria-label="Histogram of simulated NPV"></canvas><p class="muted">NPV (€ thousands); red vertical line represents zero when inside the plotted range.</p></section>
<section class="panel"><h2>Stress tests</h2><p class="muted" id="stressTitle"></p><div id="stress"></div><p class="muted">One factor changed at a time; all other assumptions and random draws held constant.</p></section></div>
<section class="panel" style="margin-top:16px"><h2>Next gate: what must be verified</h2><ol><li>Obtain measured throughput, downtime, reject rates, energy and demand from an actual line.</li><li>Confirm technology compatibility, operator needs, quality acceptance and implementation costs with subject matter experts.</li><li>Run a controlled pilot with agreed acceptance criteria and an independent quality review before any scale-up.</li></ol><p><strong>Pareto candidates:</strong> <span id="pareto"></span>. Non-dominated by median NPV, energy-intensity improvement and capital cost; not automatically approved.</p></section>
<footer>Independent illustrative case. All technology effects and costs are assumptions; no proprietary company data. No food safety or machine control claims. Model limitations and assumptions are documented in the repository.</footer>
</main><script>
const data=DATA;
const fmt=v=>Math.round(v).toLocaleString('en-GB');
const pct=v=>(v*100).toFixed(1)+'%';
const selected=data.results.find(r=>r.name===data.pilot);
document.getElementById('pilot').textContent=data.pilot ? data.pilot+' → advance to validation' : 'No concept passes the pilot screen';
document.getElementById('reason').textContent='Screening requires ≥65% positive simulated NPV, ≥95% probability of no output loss, non-increasing median reject rate and readiness ≥3/5. These thresholds are illustrative.';
document.getElementById('pareto').textContent=data.pareto.join(', ');
const metrics=document.getElementById('metrics');
for(const [label,value,detail] of [['Simulated futures',fmt(data.assumptions.trials),'Paired random draws'],['Median NPV',selected?'€'+fmt(selected.npv_median):'—','Selected concept'],['Energy intensity reduction',selected?selected.energy_intensity_reduction_pct.toFixed(1)+'%':'—','Final-year median vs baseline'],['Annual CO₂e change',selected?fmt(selected.annual_co2e_avoided_t)+' t avoided':'—','Illustrative electricity factor']]){
 const el=document.createElement('section');el.className='panel';let l=document.createElement('div');l.className='muted';l.textContent=label;let v=document.createElement('div');v.className='metric';v.textContent=value;let d=document.createElement('div');d.className='muted';d.textContent=detail;el.append(l,v,d);metrics.append(el);
}
for(const r of data.results){
 let tr=document.createElement('tr');for(const v of [r.name,fmt(r.capex),fmt(r.npv_median),pct(r.probability_positive),r.energy_intensity_reduction_pct.toFixed(1)+'%',r.reject_rate_reduction_pp.toFixed(2),r.name==='Baseline'?'—':fmt(r.capex_ceiling_65pct_eur),r.readiness+'/5',r.name==='Baseline'?'Reference':r.pilot_gate?'Pass':'Hold']){
 let td=document.createElement('td');td.textContent=v;tr.append(td)}document.getElementById('rows').append(tr);
}
const selector=document.getElementById('concept');
for(const r of data.results.filter(r=>r.name!=='Baseline')){let o=document.createElement('option');o.value=r.name;o.textContent=r.name;selector.append(o)}
selector.value=data.stress_target;
function draw(){const r=data.results.find(r=>r.name===selector.value);document.getElementById('range').textContent='P10 €'+fmt(r.npv_p10)+' · median €'+fmt(r.npv_median)+' · P90 €'+fmt(r.npv_p90);
const canvas=document.getElementById('chart'),rect=canvas.getBoundingClientRect(),dpr=window.devicePixelRatio||1;canvas.width=rect.width*dpr;canvas.height=rect.height*dpr;const ctx=canvas.getContext('2d');ctx.scale(dpr,dpr);const W=rect.width,H=rect.height,left=18,right=12,top=12,bottom=32,plotW=W-left-right,plotH=H-top-bottom,h=data.histograms[r.name],max=Math.max(...h,1);ctx.fillStyle='#267b73';for(let i=0;i<h.length;i++){let bh=h[i]/max*plotH;ctx.fillRect(left+i*plotW/h.length,H-bottom-bh,Math.max(1,plotW/h.length-1),bh)}const min=data.edges[0],hi=data.edges.at(-1),zero=left+(0-min)/(hi-min)*plotW;if(zero>=left&&zero<=W-right){ctx.strokeStyle='#bd503d';ctx.beginPath();ctx.moveTo(zero,top);ctx.lineTo(zero,H-bottom);ctx.stroke()}ctx.strokeStyle='#78918c';ctx.beginPath();ctx.moveTo(left,H-bottom);ctx.lineTo(W-right,H-bottom);ctx.stroke();ctx.fillStyle='#59706c';ctx.font='11px system-ui';ctx.textAlign='left';ctx.fillText(fmt(min/1000)+'k',left,H-10);ctx.textAlign='right';ctx.fillText(fmt(hi/1000)+'k',W-right,H-10)}
selector.addEventListener('change',draw);window.addEventListener('resize',draw);draw();
document.getElementById('stressTitle').textContent=data.stress_target+' · median NPV (€)';
const max=Math.max(...data.sensitivity.map(r=>Math.abs(r.median_npv)),1);
for(const s of data.sensitivity){let el=document.createElement('div');el.className='stress';const name=document.createElement('span');name.textContent=s.scenario;const track=document.createElement('div');track.className='track';const b=document.createElement('div');b.className='bar'+(s.median_npv<0?' negative':'');b.style.width=(Math.abs(s.median_npv)/max*100)+'%';track.append(b);const value=document.createElement('span');value.textContent=fmt(s.median_npv);el.append(name,track,value);document.getElementById('stress').append(el)}
</script></body></html>"""
    path.write_text(html.replace("DATA;",payload+";"),encoding="utf-8")
