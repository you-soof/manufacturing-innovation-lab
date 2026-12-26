"""Run the study and generate a self-contained HTML decision report."""
import argparse
import csv
import json
from pathlib import Path
from .model import load_config, evaluate, pareto, sensitivity
from .report import render


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",default="config/concepts.json")
    parser.add_argument("--out",default="outputs")
    args=parser.parse_args()
    a,c=load_config(args.config)
    rows,dist=evaluate(a,c)
    eligible=sorted([r for r in rows if r["pilot_gate"]],key=lambda r:r["npv_median"],reverse=True)
    choice=eligible[0]["name"] if eligible else None
    target=choice or max(rows[1:],key=lambda r:r["npv_median"])["name"]
    data={"assumptions":a,"concepts":c,"results":rows,"pareto":pareto(rows),"pilot":choice,
          "stress_target":target,"sensitivity":sensitivity(a,c,target)}
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    (out/"results.json").write_text(json.dumps(data,indent=2))
    with (out/"concept_comparison.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
    render(data,dist,out/"decision_report.html")
    print(f"Pilot recommendation: {choice or 'None meets screening criteria'}")
    for r in rows:
        print(f'{r["name"]:30} median NPV EUR {r["npv_median"]:12,.0f} | P(NPV>0) {r["probability_positive"]:6.1%}')
    print(f"Report: {out/'decision_report.html'}")
if __name__=="__main__":
    main()
