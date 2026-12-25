import numpy as np
import pytest

from app.core.errors import QuantumError
from app.quantum import density, gates, measurement, qiskit_engine
from app.quantum.state import apply, from_bloch, probabilities, run, zero_state

R = 1 / np.sqrt(2)
BELL = [("H", [0], 0.0), ("CNOT", [0, 1], 0.0)]


def random_ops(n: int, count: int, rng: np.random.Generator):
    names = [*gates.SINGLE_GATES, *(gates.TWO_GATES if n > 1 else ())]
    ops = []
    for _ in range(count):
        name = str(rng.choice(names))
        arity = 2 if name in gates.TWO_GATES else 1
        qubits = [int(q) for q in rng.choice(n, size=arity, replace=False)]
        theta = float(rng.uniform(-np.pi, np.pi)) if name in gates.ANGLE_GATES else 0.0
        ops.append((name, qubits, theta))
    return ops


@pytest.mark.parametrize("name", [*gates.SINGLE_GATES, *gates.TWO_GATES])
def test_every_gate_is_unitary(name):
    u = gates.matrix(name, 0.731)
    assert np.allclose(u.conj().T @ u, np.eye(u.shape[0]))


def test_random_circuits_stay_normalised():
    rng = np.random.default_rng(1)
    for n in range(1, 6):
        assert np.isclose(probabilities(run(n, random_ops(n, 40, rng))).sum(), 1)


def test_hadamard_pauli_phase_and_rotation():
    zero, one = zero_state(1), np.array([0, 1], dtype=complex)
    assert np.allclose(apply(zero, "H", [0]), [R, R])
    assert np.allclose(apply(one, "H", [0]), [R, -R])
    assert np.allclose(apply(zero, "X", [0]), one)
    assert np.allclose(apply(zero, "Y", [0]), [0, 1j])
    assert np.allclose(apply(one, "Z", [0]), -one)
    assert np.allclose(apply(one, "S", [0]), 1j * one)
    assert np.allclose(apply(one, "T", [0]), np.exp(1j * np.pi / 4) * one)
    assert np.allclose(apply(zero, "RY", [0], np.pi / 2), [R, R])
    assert np.allclose(apply(zero, "RX", [0], np.pi), [0, -1j])
    assert np.allclose(apply(zero, "RZ", [0], np.pi), [-1j, 0])


def test_cnot_uses_q0_as_most_significant_bit():
    state = run(2, [("X", [0], 0.0), ("CNOT", [0, 1], 0.0)])
    assert np.allclose(state, [0, 0, 0, 1])
    assert np.allclose(run(2, [("X", [0], 0.0)]), [0, 0, 1, 0])


def test_bell_state_partial_trace_and_entropy():
    bell = run(2, BELL)
    assert np.allclose(bell, [R, 0, 0, R])
    rho_a = density.reduced_density_matrix(bell, [0])
    assert np.allclose(rho_a, np.eye(2) / 2)
    assert np.isclose(density.von_neumann_entropy(rho_a), 1)
    assert np.isclose(density.purity(rho_a), 0.5)
    assert np.isclose(density.purity(density.density_matrix(bell)), 1)
    product = run(2, [("H", [0], 0.0)])
    assert np.isclose(density.von_neumann_entropy(density.reduced_density_matrix(product, [0])), 0)


def test_measurement_probabilities_and_collapse():
    plus = apply(zero_state(1), "H", [0])
    assert np.allclose(measurement.qubit_probabilities(plus, 0, "Z"), [0.5, 0.5])
    assert np.allclose(measurement.qubit_probabilities(plus, 0, "X"), [1, 0])
    plus_i = from_bloch(np.pi / 2, np.pi / 2)
    assert np.allclose(measurement.qubit_probabilities(plus_i, 0, "Y"), [1, 0])
    after = measurement.collapse(run(2, BELL), 0, 1)
    assert np.allclose(after, [0, 0, 0, 1])
    with pytest.raises(QuantumError):
        measurement.collapse(zero_state(1), 0, 1)


def test_sampling_matches_born_rule():
    counts = measurement.sample(np.array([0.2, 0.8]), 100_000, seed=7)
    assert counts.sum() == 100_000
    assert abs(counts[1] / 100_000 - 0.8) < 0.01


def test_numpy_engine_agrees_with_qiskit():
    rng = np.random.default_rng(42)
    for _ in range(40):
        n = int(rng.integers(1, 6))
        ops = random_ops(n, 25, rng)
        assert np.allclose(run(n, ops), qiskit_engine.statevector(n, ops), atol=1e-10)


def test_aer_counts_use_qlab_bit_order():
    assert qiskit_engine.aer_counts(2, [("X", [0], 0.0)], 100, seed=1) == {"10": 100}
    counts = qiskit_engine.aer_counts(2, BELL, 2000, seed=3)
    assert set(counts) == {"00", "11"}
    assert abs(counts["00"] / 2000 - 0.5) < 0.06


def test_exported_code_runs_and_matches(capsys):
    ops = [("H", [0], 0.0), ("CP", [0, 2], 0.7), ("RY", [1], 1.1), ("SWAP", [1, 2], 0.0)]
    namespace: dict = {}
    exec(qiskit_engine.export_code(3, ops, shots=64), namespace)  # noqa: S102 - our own generated code
    assert np.allclose(namespace["statevector"].data, run(3, ops))
    assert sum(namespace["counts"].values()) == 64


def test_invalid_wiring_is_rejected():
    with pytest.raises(QuantumError):
        apply(zero_state(2), "CNOT", [0, 0])
    with pytest.raises(QuantumError):
        apply(zero_state(2), "X", [2])
