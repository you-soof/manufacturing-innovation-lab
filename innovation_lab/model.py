"""Paired Monte Carlo simulation of packaging-line business cases."""
import json
from pathlib import Path
import numpy as np


def load_config(path):
    data = json.loads(Path(path).read_text())
    a, concepts = data["assumptions"], data["concepts"]
    if not concepts or concepts[0]["name"] != "Baseline":
        raise ValueError("First concept must be Baseline")
    for key in ("baseline_availability", "baseline_performance", "baseline_yield"):
        if not 0 < a[key] <= 1:
            raise ValueError(f"{key} must be in (0,1]")
    if any(a[k] <= 0 for k in ("hours_per_year","rated_units_per_hour","years","trials","demand_units_per_year")):
        raise ValueError("Positive horizon, demand and capacity required")
    if a["discount_rate"] < 0:
        raise ValueError("Discount rate must be nonnegative")
    if any(c["capex"] < 0 or c["annual_opex"] < 0 or not 0 <= c["implementation_weeks"] <= 52 for c in concepts):
        raise ValueError("Invalid concept costs or duration")
    return a, concepts


def lognormal(rng, cv, shape):
    """Mean-one positive multiplicative uncertainty."""
    sigma = np.sqrt(np.log1p(cv * cv))
    return rng.lognormal(-sigma**2 / 2, sigma, size=shape)


def shocks(a):
    rng = np.random.default_rng(a["seed"])
    u = a["uncertainty"]
    shape = (a["trials"], a["years"])
    return {
        "availability": rng.normal(0,u["availability_sd"],shape),
        "performance": rng.normal(0,u["performance_sd"],shape),
        "yield":rng.normal(0,u["yield_sd"],shape),
        "demand":lognormal(rng,u["demand_cv"],shape),
        "price":lognormal(rng,u["price_cv"],shape),
        "margin":lognormal(rng,u["contribution_cv"],shape),
        "effect":lognormal(rng,u["effect_cv"],(a["trials"],1)),
        "capex":lognormal(rng,u["capex_cv"],(a["trials"],))
    }


def operations(a, c, noise):
    """Model demand-constrained production; no stockpiling or excess units."""
    ramp = np.ones((1,a["years"]))
    ramp[:,0] = 1 - c["implementation_weeks"]/52
    strength = noise["effect"]*ramp
    availability = np.clip(a["baseline_availability"]+noise["availability"]+c["availability_gain"]*strength,0.01,1)
    performance = np.clip(a["baseline_performance"]+noise["performance"]+c["performance_gain"]*strength,0.01,1)
    quality = np.clip(a["baseline_yield"]+noise["yield"]+c["yield_gain"]*strength,0.01,1)
    demand = a["demand_units_per_year"]*noise["demand"]
    rate = a["rated_units_per_hour"]*performance
    hours = np.minimum(a["hours_per_year"]*availability,demand/(rate*quality))
    gross = hours*rate
    good = gross*quality
    rejects = gross-good
    # In this simplified model unused scheduled time draws idle power.
    run_kw = a["baseline_kwh_per_running_hour"]*np.maximum(0.1,1-c["running_energy_reduction"]*strength)
    idle_kw = a["baseline_idle_kw"]*np.maximum(0.1,1-c["idle_energy_reduction"]*strength)
    energy = hours*run_kw+(a["hours_per_year"]-hours)*idle_kw
    contribution = good*a["unit_contribution_eur"]*noise["margin"]
    cost = energy*a["electricity_eur_per_kwh"]*noise["price"]+rejects*a["material_cost_per_reject_eur"]
    return {"good":good,"rejects":rejects,"energy":energy,"oee":availability*performance*quality,
            "service":good/demand,"net":contribution-cost,"intensity":energy/good*1000,
            "reject_rate":rejects/gross,"carbon":energy*a["carbon_kg_per_kwh"]/1000}


def evaluate(a, concepts):
    noise = shocks(a)
    base = operations(a, concepts[0], noise)
    discount = (1+a["discount_rate"])**np.arange(1,a["years"]+1)
    results, distributions = [], {}
    for c in concepts:
        ops = operations(a,c,noise)
        first_year_fraction = np.ones(a["years"])
        first_year_fraction[0] = 1-c["implementation_weeks"]/52
        incremental = ops["net"]-base["net"]-c["annual_opex"]*first_year_fraction
        capex = c["capex"]*noise["capex"]
        npv = (incremental/discount).sum(axis=1)-capex
        cumulative = np.cumsum(incremental,axis=1)-capex[:,None]
        paid = cumulative>=0
        # First year of simple undiscounted break-even; not an interpolated payback.
        payback = np.where(paid.any(axis=1),paid.argmax(axis=1)+1,np.nan)
        energy_delta = (base["intensity"][:,-1]-ops["intensity"][:,-1])/base["intensity"][:,-1]*100
        waste_delta = (base["reject_rate"][:,-1]-ops["reject_rate"][:,-1])*100
        annual_delta = incremental[:,-1]
        q = np.quantile(npv,[.1,.5,.9])
        # Each trial's maximum affordable quoted CAPEX after cost uncertainty.
        capex_ceiling = (incremental/discount).sum(axis=1)/noise["capex"]
        row = dict(name=c["name"],description=c["description"],capex=c["capex"],readiness=c["readiness"],
                   weeks=c["implementation_weeks"],npv_p10=float(q[0]),npv_median=float(q[1]),npv_p90=float(q[2]),
                   probability_positive=float((npv>0).mean()),probability_payback=float(np.isfinite(payback).mean()),
                   net_annual_median=float(np.median(annual_delta)),
                   capex_ceiling_65pct_eur=float(max(0,np.quantile(capex_ceiling,.35))),
                   energy_intensity_reduction_pct=float(np.median(energy_delta)),
                   reject_rate_reduction_pp=float(np.median(waste_delta)),
                   annual_co2e_avoided_t=float(np.median(base["carbon"][:,-1]-ops["carbon"][:,-1])),
                   final_good_units=float(np.median(ops["good"][:,-1])),
                   final_oee_pct=float(np.median(ops["oee"][:,-1])*100),
                   final_demand_served_pct=float(np.median(ops["service"][:,-1])*100),
                   probability_no_output_loss=float((ops["good"][:,-1]>=base["good"][:,-1]-1e-6).mean()))
        row["pilot_gate"] = (c["name"]!="Baseline" and row["probability_positive"]>=.65 and
            row["probability_no_output_loss"]>=.95 and row["reject_rate_reduction_pp"]>=0 and c["readiness"]>=3)
        results.append(row)
        distributions[c["name"]] = npv.tolist()
    return results, distributions


def pareto(rows):
    """Non-dominated options, maximizing median NPV and energy savings, minimizing capex."""
    candidates = [r for r in rows if r["name"]!="Baseline"]
    objectives = lambda r: (r["npv_median"],r["energy_intensity_reduction_pct"],-r["capex"])
    def dominates(a,b):
        x,y = objectives(a),objectives(b)
        return all(i>=j for i,j in zip(x,y)) and any(i>j for i,j in zip(x,y))
    return [r["name"] for r in candidates if not any(dominates(s,r) for s in candidates if s is not r)]


def sensitivity(a, concepts, chosen):
    """One-factor stress tests using the same random draws."""
    scenarios = [("Reference",{},{}),("Demand −20%",{"demand_units_per_year":.8},{}),
                 ("Demand +20%",{"demand_units_per_year":1.2},{}),
                 ("Electricity −40%",{"electricity_eur_per_kwh":.6},{}),
                 ("Electricity +40%",{"electricity_eur_per_kwh":1.4},{}),
                 ("Contribution −30%",{"unit_contribution_eur":.7},{}),
                 ("CAPEX +30%",{},{"capex":1.3}),("Benefits −30%",{},{"benefit":.7})]
    result=[]
    for name, changes, change_c in scenarios:
        aa={**a,**{k:a[k]*v for k,v in changes.items()}}
        cc=[dict(c) for c in concepts]
        for c in cc:
            if c["name"]==chosen:
                c["capex"]*=change_c.get("capex",1)
                for k in ("availability_gain","performance_gain","yield_gain","running_energy_reduction","idle_energy_reduction"):
                    c[k]*=change_c.get("benefit",1)
        rr,_=evaluate(aa,cc)
        r=next(r for r in rr if r["name"]==chosen)
        result.append({"scenario":name,"median_npv":r["npv_median"],"probability_positive":r["probability_positive"]})
    return result
