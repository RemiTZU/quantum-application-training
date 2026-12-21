"""Backend snapshots, exact ticket synthesis and hypothetical budgets."""

from functools import lru_cache
from time import perf_counter

import numpy as np
from qiskit import transpile
from scipy.stats import binom

from pricing import SEED, POWERS, SHOTS, DF, ticket, experiment, metrics


@lru_cache
def targets():
    from iqm.qiskit_iqm.fake_backends import IQMFakeAdonis, IQMFakeApollo
    from qiskit_ibm_runtime.fake_provider import FakeManilaV2, FakeLimaV2

    return {
        "Ideal": None,
        "IBM Manila": FakeManilaV2(),
        "IBM Lima": FakeLimaV2(),
        "IQM Adonis": IQMFakeAdonis(),
        "IQM Apollo": IQMFakeApollo(),
    }


def build(name, level, power=1):
    b = targets()[name]
    q = experiment(ticket(), power)
    native = (
        ["u", "cx"]
        if b is None
        else sorted(set(b.operation_names) & {"rz", "sx", "x", "cx", "cz", "r"})
    )
    swaps = 0

    def trace(**step):
        nonlocal swaps
        swaps = max(swaps, step["dag"].count_ops().get("swap", 0))

    start = perf_counter()
    kw = dict(target=b.target) if b else dict(basis_gates=native)
    c = transpile(
        q, optimization_level=level, seed_transpiler=SEED, callback=trace, **kw
    )
    elapsed = perf_counter() - start
    duration = c.estimate_duration(b.target) if name.startswith("IBM") else None
    return c, metrics(c), elapsed, swaps, duration, native


BASIS = ["h", "x", "z", "s", "sdg", "t", "tdg", "cx", "cz"]


def logical(m, reduced):
    q = experiment(ticket(), int(m), reduced, read=False)
    return q.decompose(gates_to_decompose="ccx")


def t_cost(q):
    # Longest dependency path weighted by T or inverse T.
    clocks = dict.fromkeys(q.qubits, 0)
    count = 0
    for op in q.data:
        is_t = int(op.operation.name in ("t", "tdg"))
        count += is_t
        end = max(clocks[b] for b in op.qubits) + is_t
        for b in op.qubits:
            clocks[b] = end
    return count, max(clocks.values())


@lru_cache
def totals(reduced=True, shots=SHOTS):
    rows = []
    for m in POWERS:
        q = logical(m, reduced)
        rows.append((q.size(), q.depth(), *t_cost(q)))
    return tuple(map(int, np.sum(rows, axis=0) * shots))


def budget(
    error=0.001,
    cycle=1.0,
    failure=0.01,
    throughput=1.0,
    factories=1,
    reduced=True,
    copies=1,
    shots=SHOTS,
):
    """Serial execution. A cycle is in microseconds. Rates in states per 100 cycles."""
    gates, depth, count, td = np.array(totals(reduced, shots)) * copies
    if not (
        0 < error < 0.01
        and 0 < failure < 1
        and min(cycle, throughput, factories, copies, shots) > 0
    ):
        raise ValueError("Check assumptions")
    patches = 3 + 12 * factories
    supply = int(np.ceil(100 * count / (throughput * factories)))
    for d in range(3, 102, 2):
        compute = int((depth + len(POWERS) * shots * copies) * d)
        cycles = compute + supply
        risk = patches * cycles * 0.1 * (error / 0.01) ** ((d + 1) // 2)
        if risk <= failure:
            return dict(
                distance=d,
                logical=patches,
                physical=2 * d * d * patches,
                seconds=cycles * cycle * 1e-6,
                compute=compute,
                supply=supply,
                risk=risk,
                count=count,
                td=td,
            )
    raise ValueError("No distance through 101 meets this budget")


def bounds(euro, delta=0.05):
    """Same bounded ticket expectation. Hoeffding vs canonical QAE theorem 12."""
    eps = np.asarray(euro) / (20 * DF)
    n = np.ceil(np.log(2 / delta) / (2 * eps**2))
    # pi/M + pi²/M² <= eps. Use power-of-two phase registers.
    m = 2.0 ** np.ceil(np.log2(np.pi * (1 + np.sqrt(1 + 4 * eps)) / (2 * eps)))
    repeats = next(
        k for k in range(1, 102, 2) if binom.cdf(k // 2, k, 8 / np.pi**2) <= delta / 2
    )
    return n, m, repeats


def compare(
    euro, rate=10.0, query=1.0, encoding=1.0, efficiency=1.0, correction=10.0, setup=0.1
):
    n, m, repeats = bounds(euro)
    classical = np.array(
        [np.ones_like(n) * 2e-6, n / (rate * 1e6), np.ones_like(n) * 1e-6]
    )
    units = repeats * (m - 1)
    # One initial preparation per trial, two per controlled Grover step.
    base = units * query * 1e-6 / efficiency
    load = (2 * units + repeats) * encoding * 1e-6 / efficiency
    quantum = np.array(
        [
            np.ones_like(m) * 2e-6,
            np.ones_like(m) * 0.002,
            np.ones_like(m) * setup,
            load,
            base,
            (base + load) * (correction - 1),
            np.ones_like(m) * 0.001,
        ]
    )
    return classical, quantum
