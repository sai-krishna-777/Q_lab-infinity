"""Density matrices, partial trace and entanglement entropy."""
from __future__ import annotations

from typing import Sequence

import numpy as np
from scipy.linalg import eigvalsh

from app.core.errors import QuantumError
from app.quantum.state import num_qubits


def density_matrix(state: np.ndarray) -> np.ndarray:
    return np.outer(state, state.conj())


def reduced_density_matrix(state: np.ndarray, keep: Sequence[int]) -> np.ndarray:
    n = num_qubits(state)
    if not keep or len(set(keep)) != len(keep) or any(not 0 <= q < n for q in keep):
        raise QuantumError("`keep` must list distinct qubits of the register")
    rest = [q for q in range(n) if q not in keep]
    m = np.transpose(state.reshape([2] * n), list(keep) + rest).reshape(2 ** len(keep), -1)
    return m @ m.conj().T


def purity(rho: np.ndarray) -> float:
    return float(np.real(np.trace(rho @ rho)))


def von_neumann_entropy(rho: np.ndarray) -> float:
    """Entropy in bits."""
    values = eigvalsh(rho)
    values = values[values > 1e-12]
    return float(max(0.0, -np.sum(values * np.log2(values))))
