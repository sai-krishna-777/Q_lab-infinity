"""Quantum Fourier transform as an explicit gate sequence."""
from __future__ import annotations

import numpy as np

from app.quantum.state import apply, num_qubits


def gate_list(n: int, inverse: bool = False) -> list[tuple[str, list[int], float]]:
    ops: list[tuple[str, list[int], float]] = []
    for j in range(n):
        ops.append(("H", [j], 0.0))
        for k in range(j + 1, n):
            ops.append(("CP", [k, j], np.pi / 2 ** (k - j)))
    for i in range(n // 2):
        ops.append(("SWAP", [i, n - 1 - i], 0.0))
    if inverse:
        ops = [(name, qubits, -theta) for name, qubits, theta in reversed(ops)]
    return ops


def transform(state: np.ndarray, inverse: bool = False) -> np.ndarray:
    for name, qubits, theta in gate_list(num_qubits(state), inverse):
        state = apply(state, name, qubits, theta)
    return state
