from math import gcd

import numpy as np
import pytest

from app.algorithms import deutsch_jozsa, grover, qft, shor, teleportation
from app.core.errors import QuantumError


@pytest.mark.parametrize("n,marked", [(2, [3]), (3, [5]), (4, [1, 9]), (6, [17])])
def test_grover_matches_closed_form(n, marked):
    result = grover.run(n, marked)
    theta = np.arcsin(np.sqrt(len(marked) / 2**n))
    for k, p in enumerate(result["success_history"]):
        assert np.isclose(p, np.sin((2 * k + 1) * theta) ** 2)
    assert np.isclose(sum(result["probabilities"]), 1)


def test_grover_two_qubits_is_deterministic():
    assert np.isclose(grover.run(2, [2])["success_history"][-1], 1)


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5])
def test_qft_equals_unitary_dft_and_inverts(n):
    size = 2**n
    for j in range(size):
        basis = np.eye(size, dtype=complex)[j]
        expected = np.exp(2j * np.pi * j * np.arange(size) / size) / np.sqrt(size)
        out = qft.transform(basis)
        assert np.allclose(out, expected)
        assert np.allclose(qft.transform(out, inverse=True), basis)


def test_shor_period_distribution_for_15():
    probs = shor.period_distribution(7, 15)
    assert probs.size == 256
    assert np.isclose(probs.sum(), 1)
    peaks = [i for i, p in enumerate(probs) if p > 1e-9]
    assert peaks == [0, 64, 128, 192]


@pytest.mark.parametrize("n", [15, 21, 33, 35])
def test_shor_factors_small_composites(n):
    for a in range(2, n):
        for seed in range(8):
            result = shor.attempt(n, a, seed)
            if result["success"]:
                p, q = result["factors"]
                assert p * q == n and 1 < p < n
    # At least one coprime base must succeed through period finding (not every base does:
    # for N = 33, a = 2 has 2^5 = -1 and can never yield a factor).
    coprime = [a for a in range(2, n) if gcd(a, n) == 1]
    assert any(shor.attempt(n, a, s)["success"] for a in coprime for s in range(8))


@pytest.mark.parametrize("n", [16, 17, 25, 27, 200])
def test_shor_rejects_unsuitable_numbers(n):
    with pytest.raises(QuantumError):
        shor.attempt(n, 2)


def test_teleportation_has_unit_fidelity():
    outcomes = set()
    for seed in range(40):
        result = teleportation.run(1.1, 2.3, seed)
        outcomes.add((result["m0"], result["m1"]))
        assert np.isclose(result["fidelity"], 1)
    assert len(outcomes) == 4


def test_deutsch_jozsa():
    assert deutsch_jozsa.run(3, [0] * 8)["verdict"] == "constant"
    assert deutsch_jozsa.run(3, [1] * 8)["verdict"] == "constant"
    assert deutsch_jozsa.run(3, [0, 1, 1, 0, 1, 0, 0, 1])["verdict"] == "balanced"
    with pytest.raises(QuantumError):
        deutsch_jozsa.run(2, [1, 0, 0, 0])
