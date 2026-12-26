# Decision brief — generic packaging line

## Recommendation

Hold all concepts at the current screen; prioritize a scoped validation study for **Adaptive drive control**. The project is synthetic, independent and unaffiliated with any manufacturer.

| Metric | Adaptive drive control |
|---|---:|
| Quoted capital cost (assumption) | €135,000 |
| Median five-year incremental NPV | €-27,362 |
| P10 / P90 | €-77,125 / €35,250 |
| Simulated probability of positive NPV | 27.9% |
| Indicative CAPEX ceiling for 65% positive NPV | €92,556 |
| Final-year energy intensity reduction (median) | 16.61% |
| Final-year reject rate improvement (median percentage points) | 0.19 pp |

The median estimate is negative despite lower energy intensity. The decision changes under certain assumptions: higher electricity prices, more demand, or reduced CAPEX may improve economics. None of these assumptions is evidence of actual savings. The capex ceiling estimates the maximum quoted purchase cost supported by at least 65% of simulated futures if everything else remains unchanged; it does not establish a vendor price.

## Decision and handover gates

| Workstream | Evidence required | Proposed owner |
|---|---|---|
| Technical | Measured running/idle electricity, capacity and rate profile; compatibility requirements | Equipment engineering |
| Operations | Downtime and output logs, maintenance workflows, operator feedback | Production and service |
| Quality | Independently defined quality acceptance criteria and failure modes | Quality specialist |
| Commercial | Demand forecasts, quotes, delivery and operating costs | Finance and procurement |
| Governance | Agreed acceptance criteria, risk register, evidence review and next-stage approval | Innovation lead |

## Validation study plan

1. Baseline: measure representative operating periods, covering product mix, demand, idle time, throughput, rejects and electricity. Document measurement uncertainty.
2. Concept verification: review assumptions and implementation scope with qualified subject matter experts. Confirm compatibility, safety and quality requirements independently.
3. Budget: obtain actual quotes and model changeover/installation disruption, maintenance, training and service assumptions. Use risk ranges based on evidence.
4. Controlled pilot: agree an evaluation protocol and success criteria before collecting data, including output, energy intensity, rejection indicators and operator feedback.
5. Decision: update the model with measured results and out-of-sample validation; compare alternatives, record residual risks, and hand over only if the independent decision gate is met.

## Assumptions and limitations

Annual independent exogenous shocks and persistent concept-effect/CAPEX shocks are stylized; correlations, shifts, maintenance events, product mix and supply constraints are omitted. Normal availability/performance/yield shocks are clipped; multiplicative uncertainty is mean-one lognormal. Demand is assumed exogenous. Excess production is not monetized. Cash flow omits tax, inflation, financing, salvage value, inventory and installation downtime costs. The OEE-like indicator is theoretical availability × performance × quality; it is not measured OEE and does not include demand-driven idle in availability. Energy is calculated as running hours × running kW plus idle hours × idle kW. Reject cost is incremental material cost only. Output and cost are paired under identical random draws across concepts. Medians and percentile ranges are simulated, not empirical. The readiness score and screening criteria are illustrative governance assumptions.

No machine setting, packaging process control, food safety or quality certification is provided. All scenario values need independent validation before any real-world decision.
