"""One contract, two distributions. Times use the local monotonic clock."""

from time import perf_counter, process_time

import numpy as np
from scipy.special import ndtr, xlogy
from qiskit import QuantumCircuit, transpile, ClassicalRegister
from qiskit.circuit.library import StatePreparation, RYGate
from qiskit.quantum_info import Statevector

SPOT, K, RATE, TERM, VOL = 100.0, 100.0, 0.04, 0.25, 0.20
DF = np.exp(-RATE * TERM)
POWERS = np.array([0, 1, 2, 4, 8])
SHOTS = 128
SEED = 27


def payoff(stock, strike=K):
    return np.maximum(np.asarray(stock) - strike, 0.0)


def black_scholes():
    width = VOL * np.sqrt(TERM)
    d1 = (np.log(SPOT / K) + RATE * TERM) / width + width / 2
    return SPOT * ndtr(d1) - DF * K * ndtr(d1 - width)


def stock(z, t=TERM):
    return SPOT * np.exp((RATE - VOL**2 / 2) * t + VOL * np.sqrt(t) * z)


def monte(n, seed=SEED):
    start = perf_counter()
    rng = np.random.default_rng(seed)
    ready = perf_counter()
    cpu = process_time()
    samples = DF * payoff(stock(rng.standard_normal(n)))
    mean = samples.mean()
    used = process_time() - cpu
    ended = perf_counter()
    return (
        samples,
        mean,
        samples.std(ddof=1) / np.sqrt(n),
        ready - start,
        ended - ready,
        used,
    )


def data(bits=None):
    if bits is None:
        return np.array([90.0, 100.0, 100.0, 120.0]), np.full(4, 0.25), 20.0
    # Equal-width normal bins, with tail mass folded into the outer bins.
    edges = np.linspace(-4, 4, 2**bits + 1)
    weights = np.diff(np.r_[0.0, ndtr(edges[1:-1]), 1.0])
    return stock((edges[1:] + edges[:-1]) / 2), weights, 60.0


def prepare(table, toy=False):
    prices, weights, cap = table
    n = len(weights).bit_length() - 1
    a = QuantumCircuit(n + 1, name="A")
    if toy:
        a.h([0, 1])
        a.ccx(0, 1, 2)
    else:
        a.append(StatePreparation(np.sqrt(weights)), range(n))
        for i, value in enumerate(payoff(prices)):
            if value:
                angle = 2 * np.arcsin(np.sqrt(value / cap))
                a.append(RYGate(angle).control(n, ctrl_state=i), range(n + 1))
    return a


def experiment(a, m, reduced=False, read=True):
    """Amplitude amplification, up to global phase. Reduction only for toy A."""
    n = a.num_qubits - 1
    q = a.copy()
    for _ in range(m):
        if reduced:
            if n != 2 or a.count_ops().get("ccx") != 1:
                raise ValueError("This identity requires the ticket circuit")
            # Last CCX of A, then Z, then first CCX of inverse A.
            q.data.pop()
            q.z(2)
            q.cz(0, 1)
            q.h([0, 1])
        else:
            q.z(n)
            q.compose(a.inverse(), inplace=True)
        q.x(range(n + 1))
        q.h(n)
        q.mcx(list(range(n)), n)
        q.h(n)
        q.x(range(n + 1))
        q.compose(a, inplace=True)
    if read:
        q.add_register(ClassicalRegister(1))
        q.measure(n, 0)
    return q


def probability(q):
    state = Statevector.from_instruction(q)
    return state.probabilities([q.num_qubits - 1])[1]


def fit(hits, shots):
    # Maximum likelihood on a fine angular grid. xlogy handles zero counts.
    theta = np.linspace(0, np.pi / 2, 65537)
    p = np.sin(np.outer(2 * POWERS + 1, theta)) ** 2
    loglike = (xlogy(hits[:, None], p) + xlogy((shots - hits)[:, None], 1 - p)).sum(
        axis=0
    )
    return np.sin(theta[loglike.argmax()]) ** 2


def run(bits=None, shots=SHOTS, seed=SEED):
    t0 = perf_counter()
    table = data(bits)
    prices, weights, cap = table
    t1 = perf_counter()
    a = prepare(table, bits is None)
    circuits = [experiment(a, int(m)) for m in POWERS]
    t2 = perf_counter()
    rng = np.random.default_rng(seed)
    # Exact Qiskit probabilities, then independent binomial shot simulation.
    probs = [probability(q.remove_final_measurements(inplace=False)) for q in circuits]
    hits = rng.binomial(shots, probs)
    t3 = perf_counter()
    estimate = DF * cap * fit(hits, shots)
    t4 = perf_counter()
    return dict(
        price=estimate,
        exact=DF * weights @ payoff(prices),
        hits=hits,
        times=np.diff([t0, t1, t2, t3, t4]),
        circuits=circuits,
        a=a,
        table=table,
    )


def workload(shots=SHOTS):
    rounds = int(POWERS.sum()) * shots
    runs = len(POWERS) * shots
    return runs, runs + rounds, rounds, rounds


def basic(q):
    return transpile(
        q, basis_gates=["u", "cx"], optimization_level=0, seed_transpiler=SEED
    )


def metrics(q):
    ops = [x for x in q.data if x.operation.name not in ("barrier", "measure")]
    return (
        len({b for x in ops for b in x.qubits}),
        len(ops),
        sum(len(x.qubits) == 2 for x in ops),
        q.depth(lambda x: x.operation.name not in ("barrier", "measure")),
    )


def ticket():
    return prepare(data(), True)
