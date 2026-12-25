"""Gate matrices. Two-qubit matrices act on |first second> with `first` most significant."""
from __future__ import annotations

import numpy as np

from app.core.errors import QuantumError

SINGLE_GATES = ("I", "X", "Y", "Z", "H", "S", "T", "RX", "RY", "RZ", "P")
TWO_GATES = ("CNOT", "CZ", "SWAP", "CP")
ANGLE_GATES = frozenset({"RX", "RY", "RZ", "P", "CP"})


def matrix(name: str, theta: float = 0.0) -> np.ndarray:
    c, s = np.cos(theta / 2), np.sin(theta / 2)
    r = 1 / np.sqrt(2)
    table = {
        "I": [[1, 0], [0, 1]],
        "X": [[0, 1], [1, 0]],
        "Y": [[0, -1j], [1j, 0]],
        "Z": [[1, 0], [0, -1]],
        "H": [[r, r], [r, -r]],
        "S": [[1, 0], [0, 1j]],
        "T": [[1, 0], [0, np.exp(1j * np.pi / 4)]],
        "RX": [[c, -1j * s], [-1j * s, c]],
        "RY": [[c, -s], [s, c]],
        "RZ": [[np.exp(-1j * theta / 2), 0], [0, np.exp(1j * theta / 2)]],
        "P": [[1, 0], [0, np.exp(1j * theta)]],
        "CNOT": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]],
        "CZ": np.diag([1, 1, 1, -1]),
        "SWAP": [[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]],
        "CP": np.diag([1, 1, 1, np.exp(1j * theta)]),
    }
    if name not in table:
        raise QuantumError(f"Unknown gate: {name}")
    return np.asarray(table[name], dtype=complex)
