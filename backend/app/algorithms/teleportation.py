"""Quantum teleportation (q0 message, q1 Alice, q2 Bob)."""
from __future__ import annotations

import numpy as np

from app.quantum import measurement
from app.quantum.state import apply, from_bloch


def run(theta: float, phi: float, seed: int | None = None) -> dict:
    rng = np.random.default_rng(seed)
    message = from_bloch(theta, phi)
    state = np.kron(message, np.array([1, 0, 0, 0], dtype=complex))
    state = apply(apply(state, "H", [1]), "CNOT", [1, 2])
    state = apply(apply(state, "CNOT", [0, 1]), "H", [0])
    bits = []
    for qubit in (0, 1):
        p = measurement.qubit_probabilities(state, qubit)
        outcome = int(rng.random() >= p[0])
        state = measurement.collapse(state, qubit, outcome)
        bits.append(outcome)
    m0, m1 = bits
    if m1:
        state = apply(state, "X", [2])
    if m0:
        state = apply(state, "Z", [2])
    offset = (m0 << 2) | (m1 << 1)
    output = state[offset : offset + 2]
    return {"m0": m0, "m1": m1, "fidelity": float(abs(np.vdot(message, output)) ** 2)}
