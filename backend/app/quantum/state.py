"""NumPy statevector simulator. Qubit 0 is the most significant bit."""
from __future__ import annotations

from typing import Iterable, Sequence

import numpy as np

from app.core.config import MAX_QUBITS
from app.core.errors import QuantumError
from app.quantum import gates


def zero_state(n: int) -> np.ndarray:
    if not 1 <= n <= MAX_QUBITS:
        raise QuantumError(f"Qubit count must be between 1 and {MAX_QUBITS}")
    state = np.zeros(2**n, dtype=complex)
    state[0] = 1
    return state


def num_qubits(state: np.ndarray) -> int:
    return int(np.log2(state.size))


def from_bloch(theta: float, phi: float) -> np.ndarray:
    return np.array([np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)], dtype=complex)


def apply(state: np.ndarray, name: str, qubits: Sequence[int], theta: float = 0.0) -> np.ndarray:
    n = num_qubits(state)
    arity = 2 if name in gates.TWO_GATES else 1
    if len(qubits) != arity or len(set(qubits)) != arity or any(not 0 <= q < n for q in qubits):
        raise QuantumError(f"{name} needs {arity} distinct qubit(s) in range 0..{n - 1}")
    tensor = state.reshape([2] * n)
    u = gates.matrix(name, theta).reshape([2] * (2 * arity))
    out = np.tensordot(u, tensor, axes=(list(range(arity, 2 * arity)), list(qubits)))
    out = np.moveaxis(out, list(range(arity)), list(qubits))
    return out.reshape(-1)


def run(n: int, ops: Iterable[tuple[str, Sequence[int], float]]) -> np.ndarray:
    state = zero_state(n)
    for name, qubits, theta in ops:
        state = apply(state, name, qubits, theta)
    return state


def probabilities(state: np.ndarray) -> np.ndarray:
    return np.abs(state) ** 2


def depth(n: int, ops: Iterable[tuple[str, Sequence[int], float]]) -> int:
    level = [0] * n
    for _, qubits, _theta in ops:
        nxt = max(level[q] for q in qubits) + 1
        for q in qubits:
            level[q] = nxt
    return max(level, default=0)
