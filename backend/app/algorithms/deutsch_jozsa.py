"""Deutsch-Jozsa in its phase-oracle form."""
from __future__ import annotations

import numpy as np

from app.core.errors import QuantumError
from app.quantum.state import apply


def run(n: int, table: list[int]) -> dict:
    size = 2**n
    if len(table) != size or any(v not in (0, 1) for v in table):
        raise QuantumError(f"The truth table needs {size} values of 0 or 1")
    if sum(table) not in (0, size, size // 2):
        raise QuantumError("Deutsch-Jozsa requires f to be constant or balanced")
    state = np.full(size, 1 / np.sqrt(size), dtype=complex)
    state *= np.where(np.array(table), -1, 1)
    for q in range(n):
        state = apply(state, "H", [q])
    p_zero = float(abs(state[0]) ** 2)
    return {"p_all_zero": p_zero, "verdict": "constant" if p_zero > 0.5 else "balanced",
            "probabilities": (np.abs(state) ** 2).tolist()}
