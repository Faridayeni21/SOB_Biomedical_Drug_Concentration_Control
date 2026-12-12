"""Read-only analysis of official BioAutoSim exports; no simulator changes."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SCENARIOS = ['nominal', 'disturbance', 'gain_shift', 'noisy', 'sensor_dropout']
METRICS = ['RMSE', 'IAE', 'time_in_band_fraction', 'safety_violation_fraction',
           'safety_excess_integral', 'max_safety_excess', 'control_energy',
           'total_variation', 'limiter_fraction']

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('--final', action='store_true', help='Require official 125-run protocol')
    args = parser.parse_args()
    src = args.source
    meta = json.loads((src / 'run-metadata.json').read_text())
    with (src / 'metrics.csv').open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    def key(r):
        return (r['controller'], r['scenario'], int(r['seed']), r['training_seed'])
    counts = Counter(key(r) for r in rows)
    if args.final:
        expected = {(c,s,e,t) for c in ['classical','adaptive','qlearning']
                    for s in SCENARIOS for e in range(10000,10005)
                    for t in (['11','22','33'] if c=='qlearning' else [''])}
        assert meta['complete_final_protocol'] is True and meta['mode']=='final-suite', 'Not final suite'
        assert meta['episodes_per_training_seed'] >= 300
        assert meta['training_seeds']==[11,22,33] and meta['evaluation_seeds']==list(range(10000,10005))
    else:
        expected = {('demo',s,e,'') for s in SCENARIOS for e in [9001,9002]}
        assert meta['mode']=='development' and meta['complete_final_protocol'] is False, 'Expected demo development'
    assert meta['plant']=='drug' and all(r['plant']=='drug' for r in rows)
    assert set(counts)==expected and all(n==1 for n in counts.values()), 'Missing, extra or duplicate runs'
    assert len(rows)==meta['n_evaluation_runs']
    def failed(r):
        return r['failed'].lower()=='true' or float(r['completion_fraction'])<1
    assert sum(failed(r) for r in rows)==meta['failed_runs']
    out = src / 'analysis_a4'; out.mkdir(exist_ok=True)
    groups=defaultdict(list)
    for r in rows: groups[r['controller'],r['scenario']].append(r)
    summary=[]; safety=[]
    for (c,s), group in sorted(groups.items()):
        completed=[r for r in group if not failed(r)]
        item=dict(controller=c,scenario=s,n_runs=len(group),failed_runs=len(group)-len(completed))
        for m in METRICS:
            vals=[float(r[m]) for r in completed if r[m]!='']
            item[m+'_mean']=float(np.mean(vals)) if vals else None
            item[m+'_sd']=float(np.std(vals)) if vals else None
        summary.append(item)
        safety.append(dict(controller=c,scenario=s,n_runs=len(group),failed_runs=item['failed_runs'],
                           runs_with_observed_violation=sum(float(r['safety_violation_fraction'])>0 for r in group if r['max_safety_excess']!=''),
                           runs_without_safety_trace=sum(r['max_safety_excess']=='' for r in group),
                           violation_fraction_mean_completed=item['safety_violation_fraction_mean'],
                           integrated_excess_mean_completed=item['safety_excess_integral_mean'],
                           maximum_excess_observed=max((float(r['max_safety_excess']) for r in group if r['max_safety_excess']!=''),default=None)))
    def write(name, data, fields=None):
        with (out/name).open('w', newline='', encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=fields or list(data[0])); w.writeheader(); w.writerows(data)
    write('evaluation_summary.csv',summary); write('safety_summary.csv',safety)
    write('failed_runs.csv',[r for r in rows if failed(r)],list(rows[0]))
    completed=[r for r in rows if not failed(r)]
    worst=sorted(completed,key=lambda r:(float(r['safety_excess_integral']),float(r['IAE'])),reverse=True)[:5]
    write('difficult_cases.csv',worst,list(rows[0]))
    lookup={(r['controller'],r['scenario']):r for r in summary}
    controllers=sorted({r['controller'] for r in rows})
    x=np.arange(len(SCENARIOS)); width=.8/len(controllers)
    for metric,label in [('RMSE','RMSE'),('control_energy','Normalized input burden'),('total_variation','Input total variation'),('safety_excess_integral','Integrated safety excess')]:
        fig,ax=plt.subplots(figsize=(10,4))
        for i,c in enumerate(controllers):
            means=[lookup[c,s][metric+'_mean'] for s in SCENARIOS]
            sds=[lookup[c,s][metric+'_sd'] for s in SCENARIOS]
            valid=[j for j,v in enumerate(means) if v is not None]
            ax.bar(x[valid]+(i-(len(controllers)-1)/2)*width,[means[j] for j in valid],width,yerr=[sds[j] for j in valid],capsize=3,label=c)
        ax.set_xticks(x,SCENARIOS,rotation=15); ax.set_ylabel(label)
        ax.set_title(('Final' if args.final else 'DEMO only')+' | Completed runs: mean ± descriptive SD')
        ax.legend(); fig.tight_layout(); fig.savefig(out/f'{metric}.png',dpi=150); plt.close(fig)
    report=dict(protocol_checked=True,mode=meta['mode'],runs=len(rows),failed_runs=sum(failed(r) for r in rows),complete_final_protocol=meta['complete_final_protocol'],notes=['Protocol completeness does not imply safety.','Failed runs are retained separately; means and SD use completed runs only.','Difficult cases ranked by integrated excess then IAE among completed runs.'])
    (out/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2)); print('Analysis saved to',out)
if __name__=='__main__': main()
