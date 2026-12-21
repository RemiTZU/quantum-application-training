"""Run from the root with python -m pytest -q."""

from pathlib import Path
import sys

import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector
from scipy.integrate import quad
from scipy.stats import norm, binom

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pricing as p
import costs as c


def test_prices():
    prices, w, _ = p.data()
    assert w @ p.payoff(prices) == 5
    assert 5 * p.DF == pytest.approx(4.95024917)
    price = quad(
        lambda z: norm.pdf(z) * max(p.stock(z) - 100, 0) * p.DF, -10, 10, points=[-0.05]
    )[0]
    assert p.black_scholes() == pytest.approx(price, abs=1e-9)
    _, mean, se, *_ = p.monte(200000)
    assert abs(mean - price) < 4 * se


@pytest.mark.parametrize("bits", [None, 2, 3, 4])
def test_encoding_and_amplification(bits):
    table = p.data(bits)
    prices, w, cap = table
    assert np.isclose(w.sum(), 1) and p.payoff(prices).max() <= cap
    a = p.prepare(table, bits is None)
    probs = Statevector.from_instruction(a).probabilities().reshape(2, -1)
    np.testing.assert_allclose(probs.sum(axis=0), w, atol=1e-10)
    np.testing.assert_allclose(probs[1], w * p.payoff(prices) / cap, atol=1e-10)
    theta = np.arcsin(np.sqrt(w @ p.payoff(prices) / cap))
    for m in p.POWERS:
        q = p.experiment(a, int(m), read=False)
        assert np.isclose(p.probability(q), np.sin((2 * m + 1) * theta) ** 2, atol=1e-9)


def test_likelihood():
    for value in [0.03, 0.25, 0.48, 0.92]:
        freq = np.sin((2 * p.POWERS + 1) * np.arcsin(np.sqrt(value))) ** 2
        assert p.fit(np.rint(freq * 100000), 100000) == pytest.approx(
            value, abs=0.00005
        )
    assert abs(p.run()["price"] - 5 * p.DF) < 0.05
    assert p.workload() == (640, 2560, 1920, 1920)


@pytest.mark.parametrize("level", range(4))
@pytest.mark.parametrize(
    "name", ["Ideal", "IBM Manila", "IBM Lima", "IQM Adonis", "IQM Apollo"]
)
def test_translation(name, level):
    backend = c.targets()[name]
    for m in (1, 2):
        circuit, stats, _, swaps, duration, native = c.build(name, level, m)
        assert stats[0] >= 3 and stats[1] >= stats[2] > 0 and swaps >= 0
        assert (duration is not None) == name.startswith("IBM")
        # Compact idle wires on Apollo. Follow the actual routed readout.
        wires = [
            b for b in circuit.qubits if any(b in op.qubits for op in circuit.data)
        ]
        compact = QuantumCircuit(len(wires))
        for op in circuit.data:
            ids = [circuit.find_bit(b).index for b in op.qubits]
            if op.operation.name == "measure":
                flag = wires.index(op.qubits[0])
                continue
            assert op.operation.name in native
            if backend:
                assert backend.target.instruction_supported(
                    op.operation.name, tuple(ids)
                )
            compact.append(op.operation, [wires.index(b) for b in op.qubits])
        prob = Statevector.from_instruction(compact).probabilities([flag])[1]
        assert prob == pytest.approx(np.sin((2 * m + 1) * np.pi / 6) ** 2, abs=1e-8)


@pytest.mark.parametrize("m", p.POWERS)
def test_exact_synthesis(m):
    ref = Operator(p.experiment(p.ticket(), int(m), read=False))
    for reduced in (False, True):
        q = c.logical(m, reduced)
        assert set(q.count_ops()).issubset(c.BASIS)
        assert ref.equiv(Operator(q))
        assert c.t_cost(q)[0] == 7 * (1 + (1 if reduced else 3) * m)


def test_resources():
    q = QuantumCircuit(3)
    q.t([0, 1])
    q.cx(0, 2)
    q.tdg(2)
    assert c.t_cost(q) == (3, 2)
    assert c.totals()[2] == 17920 and c.totals(False)[2] == 44800
    r = c.budget()
    assert r["physical"] == 2 * 17**2 * 15
    assert r["supply"] == 1792000 and r["compute"] == (35840 + 640) * 17
    assert r["risk"] <= 0.01 and c.budget(cycle=10)["seconds"] == pytest.approx(
        10 * r["seconds"]
    )
    assert c.budget(error=0.003)["distance"] > r["distance"]
    assert c.budget(factories=4)["supply"] < r["supply"]
    with pytest.raises(ValueError):
        c.budget(error=0.01)


def test_confidence_and_crossover():
    x = np.geomspace(1, 1e-5, 450)
    n, m, k = c.bounds(x)
    eps = x / (20 * p.DF)
    assert (2 * np.exp(-2 * n * eps**2) <= 0.050000001).all()
    assert (np.pi / m + (np.pi / m) ** 2 <= eps).all()
    assert binom.cdf(k // 2, k, 8 / np.pi**2) <= 0.025 and k == 9
    classical, quantum = c.compare(x)
    gap = classical.sum(0) - quantum.sum(0)
    assert gap[0] < 0 < gap[-1]
    classical, quantum = c.compare(x, rate=100, encoding=100, correction=10000)
    assert (classical.sum(0) < quantum.sum(0)).all()
    assert np.all(c.compare(x, correction=1)[1][-2] == 0)
