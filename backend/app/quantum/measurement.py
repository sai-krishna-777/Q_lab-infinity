"""Born-rule probabilities, sampling and state collapse (classical simulation)."""
from __future__ import annotations

import numpy as np

from app.core.errors import QuantumError
from app.quantum import gates
from app.quantum.state import num_qubits


def basis_change(basis: str) -> np.ndarray:
    """Unitary mapping the measurement basis onto the computational basis."""
    if basis == "Z":
        return np.eye(2, dtype=complex)
    if basis == "X":
        return gates.matrix("H")
    if basis == "Y":
        return gates.matrix("H") @ gates.matrix("P", -np.pi / 2)
    raise QuantumError("Basis must be X, Y or Z")


def _apply_single(state: np.ndarray, u: np.ndarray, qubit: int) -> np.ndarray:
    n = num_qubits(state)
    if not 0 <= qubit < n:
        raise QuantumError("Qubit out of range")
    tensor = np.tensordot(u, state.reshape([2] * n), axes=([1], [qubit]))
    return np.moveaxis(tensor, 0, qubit).reshape(-1)


def qubit_probabilities(state: np.ndarray, qubit: int, basis: str = "Z") -> np.ndarray:
    n = num_qubits(state)
    rotated = _apply_single(state, basis_change(basis), qubit).reshape([2] * n)
    probs = np.abs(rotated) ** 2
    return probs.sum(axis=tuple(a for a in range(n) if a != qubit))


def collapse(state: np.ndarray, qubit: int, outcome: int, basis: str = "Z") -> np.ndarray:
    n = num_qubits(state)
    u = basis_change(basis)
    rotated = _apply_single(state, u, qubit).reshape([2] * n).copy()
    index: list[slice | int] = [slice(None)] * n
    index[qubit] = 1 - outcome
    rotated[tuple(index)] = 0
    norm = np.linalg.norm(rotated)
    if norm < 1e-12:
        raise QuantumError("Outcome has zero probability")
    return _apply_single(rotated.reshape(-1) / norm, u.conj().T, qubit)


def sample(probs: np.ndarray, shots: int, seed: int | None = None) -> np.ndarray:
    rng = np.random.default_rng(seed)
    p = np.clip(probs, 0, None)
    return rng.multinomial(shots, p / p.sum())
