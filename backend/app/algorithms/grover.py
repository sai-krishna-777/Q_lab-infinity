"""Grover search by exact statevector evolution."""
from __future__ import annotations

import numpy as np

from app.core.errors import QuantumError


def optimal_iterations(n: int, marked_count: int) -> int:
    theta = np.arcsin(np.sqrt(marked_count / 2**n))
    return max(0, int(np.floor(np.pi / (4 * theta) - 0.5 + 0.5)))


def run(n: int, marked: list[int], iterations: int | None = None) -> dict:
    size = 2**n
    marked = sorted(set(marked))
    if not marked or len(marked) >= size or any(not 0 <= m < size for m in marked):
        raise QuantumError("Mark at least one, but not every, basis state")
    k = optimal_iterations(n, len(marked)) if iterations is None else iterations
    state = np.full(size, 1 / np.sqrt(size), dtype=complex)
    history = [float(np.sum(np.abs(state[marked]) ** 2))]
    for _ in range(k):
        state[marked] *= -1
        state = 2 * state.mean() - state
        history.append(float(np.sum(np.abs(state[marked]) ** 2)))
    return {
        "iterations": k,
        "optimal_iterations": optimal_iterations(n, len(marked)),
        "success_history": history,
        "probabilities": (np.abs(state) ** 2).tolist(),
    }
