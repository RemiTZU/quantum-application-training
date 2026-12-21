# Quantum application training

Two hours for Quandela's business team to investigate one question. **How much should we pay today for the right to buy a €100 share for €100 in three months?** Follow the price from a bag of tickets to a quantum circuit and decide what evidence would justify a claim of faster pricing. No finance, physics or coding background is needed.

| Session | Live activity | Outcome |
| --- | --- | --- |
| [1 · From business to quantum circuit](notebooks/finance/01_from_business_to_quantum_circuit.ipynb) · 60 min | Change the strike, draw random prices and try amplitude estimation | Explain what one measurement tells you and why two estimates can differ |
| [2 · From circuit to fault tolerance](notebooks/finance/02_from_quantum_circuit_to_ftqc.ipynb) · 60 min | Compare four device models, budget error correction and challenge a speedup claim | Distinguish fewer calls from less elapsed time |

## Start locally

Use 64-bit **Python 3.12** with pip. Download or clone this repository. Open a terminal in its root. Create an environment once.

**macOS or Linux**

```sh
python3.12 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**All systems**

```sh
python -m pip install -r requirements.txt
python -m pip check
python -m jupyterlab
```

The first installation needs internet access. Both workshops run locally without cloud services, access keys or account setup. For future sessions activate the environment and run `python -m jupyterlab`.

1. Open a notebook under `notebooks/finance/` and choose the Python kernel from this environment.
2. Select **Run → Run All Cells** before presenting. Wait for the first imports, font setup and compilation. Each notebook works independently. Source cells start collapsed in JupyterLab.
3. Try a menu. The new result appears above the initial example so the group can compare both. Re-run a cell to reset it. If widgets do not render, the initial charts remain visible after execution. Reopen in this environment's JupyterLab for live controls. GitHub displays the unexecuted source.
4. Read the [facilitator guide](FACILITATOR.md) before the session. Keep optional sections closed during the first pass.

## What the numbers mean

The €5 average is a four-ticket arithmetic example. The €4.4852 continuous-model reference has different probabilities. Both sessions use the same pricing functions and the same Qiskit likelihood experiment. The final confidence comparison uses canonical QAE bounds separately.

Only local CPU work is timed. Circuits are simulated ideally or translated using bundled IBM and IQM targets. IBM instruction times are snapshot estimates. Missing durations are shown as unknown. The fault-tolerant budget and crossover are illustrative scenarios. They describe no Quandela product or hardware commitment. No financial recommendation or demonstrated commercial advantage is implied.

## Repository and validation

- [AGENTS.md](AGENTS.md) sets permanent training requirements. [References](references/README.md) link the readings and SDKs.
- `src/pricing.py` contains pricing, state preparation and estimation. `src/costs.py` contains compilation, exact synthesis and cost assumptions.
- `src/studio.py` draws the original illustrations, charts and controls. The `assets/` directory is reserved for shared media.
- `requirements.txt` pins the direct dependencies. `.gitignore` excludes environments and local files. The first workshop is finance. Chemistry and pharmaceutical applications may follow.

Run from the root with the environment active.

```sh
python -m pytest -q
python tests/run_notebooks.py
```

The first command checks prices, probability encoding, amplified outcomes, SDK targets, exact circuit equivalence, resource calculations and crossover assumptions. The second runs the two notebooks in separate new kernels without saving outputs. Random draws and transpiler seeds are fixed. Timings and compiler choices can vary by machine.
