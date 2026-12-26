# Manufacturing Innovation Lab

**An auditable early-stage innovation study for a generic packaging line.**

This independent, synthetic case compares four engineering concepts using a demand-constrained production simulation, paired Monte Carlo uncertainty, discounted incremental cash flow, Pareto analysis and transparent stage-gate logic. It is not a Tetra Pak project or an operational digital twin. No proprietary data, vendor prices or plant measurements are used.

![Decision study workflow](docs/workflow.png)

## Decision question

Given limited development resources, which of four technology concepts deserves further validation? What would have to change to make it viable? A credible early innovation process must be willing to recommend **hold** rather than assume that technological improvement creates positive economic value.

### Run locally

Requires Python 3.11+.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m innovation_lab
```

Open `outputs/decision_report.html` in a browser. It works offline and lets you explore each concept's simulated NPV distribution. The CSV and JSON files preserve the underlying results for analysis or reporting.

## Model design

- Four concepts and one no-investment comparator. All values in `config/concepts.json` are transparent scenario assumptions, not facts about equipment.
- Annual capacity is limited by scheduled hours, availability and performance. Good output is also capped by uncertain demand; material rejects are the difference between gross and good output.
- Running and idle consumption are explicitly differentiated. Electricity-associated CO₂e is calculated using an assumed constant emissions factor, not a lifecycle assessment.
- An annual operating contribution is calculated from units sold, unit contribution, rejected material cost and electricity cost. Unit contribution excludes the explicitly modelled electricity and reject cost. No terminal value, tax, financing or inflation assumptions.
- The model applies a partial implementation-year benefit and operating cost; no claimed outage or installation disruption.
- 3,000 paired five-year simulations reuse identical exogenous draws across concepts. Random demand, electricity price, margin, process performance and cost uncertainty capture illustrative downside risk. Effects and CAPEX have persistent trial-level uncertainty.
- The three optimization criteria are median NPV, energy-intensity reduction, and capital cost. A Pareto front is descriptive rather than an automatic recommendation.

## Findings from the included scenario

The default configuration recommends **holding all concepts at the screen**. Adaptive drive control has the strongest median NPV but does not pass the probability-of-positive-NPV gate. See the [decision brief](docs/decision-brief.md) for the numerical findings, assumptions, validation plan and proposed stakeholder handover.

## Structure

| Path | Purpose |
|---|---|
| `config/concepts.json` | Assumptions and concept definitions |
| `innovation_lab/model.py` | Paired simulation, metrics, screening, Pareto and stress tests |
| `innovation_lab/report.py` | Standalone interactive HTML report |
| `innovation_lab/__main__.py` | Reproducible CLI and output exports |
| `tests/test_model.py` | Unit and invariant tests |
| `outputs/` | Reproducible example results |
| `docs/` | Executive decision brief and method limitations |

## Limits and authorship

This is a screening prototype, not a validated physical simulation, production-control system, quality certification, or investment recommendation. No claim is made about food safety, packaging effectiveness, real-world performance or vendor technology. It was prepared with AI-assisted coding; readers should inspect, run and challenge the assumptions before representing the work as their own competence. The next step is measurement-based calibration and independent validation, not live deployment.
