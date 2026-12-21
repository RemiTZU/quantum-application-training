# Quantum application training

Quandela's business team will use these workshops to explore where quantum computing might help solve a business problem, what it would cost and what evidence supports the claim. No background in quantum computing or the industry is required.

Finance is the first planned topic. Chemistry and pharmaceutical applications may follow. Each use case will take two hours, with one hour per interactive Jupyter notebook.

**Project status** — This repository contains the setup and authoring guidelines. There are no workshops to run yet.

## Run JupyterLab locally

Install Python 3 with pip. Open a terminal in the repository root and create an isolated environment.

```sh
python3 -m venv .venv
source .venv/bin/activate
```

On Windows, use these PowerShell commands instead.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

With the environment active, install the dependencies and start JupyterLab.

```sh
python -m pip install -r requirements.txt
jupyter lab
```

In the browser, open `notebooks/finance/`. Once a workshop is available, open its first `.ipynb` file and press **Shift+Enter** to run each cell in order. Continue with the second notebook. No paid cloud account or API credentials are required.

For later sessions, activate the same environment and run `jupyter lab` again.

## Repository guide

| Path | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Permanent workshop and delivery requirements |
| `requirements.txt` | Python packages for local use |
| `.gitignore` | Local files excluded from Git |
| `notebooks/finance/` | Future finance workshops |
| `src/` | Reusable Python code for more complex tasks |
| `assets/` | Figures and other workshop materials |
| [references/](references/README.md) | Scientific sources and links |
| `tests/` | Tests for the Python code |
