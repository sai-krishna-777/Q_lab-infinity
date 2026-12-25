"""Qiskit / Qiskit Aer integration.

Qiskit orders qubits little-endian (q0 is the rightmost bit). Everything returned from
this module is converted to the Q-LAB convention (q0 is the leftmost bit).
"""
from __future__ import annotations

from typing import Sequence

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator

Op = tuple[str, Sequence[int], float]

_METHODS = {
    "I": "id", "X": "x", "Y": "y", "Z": "z", "H": "h", "S": "s", "T": "t",
    "RX": "rx", "RY": "ry", "RZ": "rz", "P": "p",
    "CNOT": "cx", "CZ": "cz", "SWAP": "swap", "CP": "cp",
}
_ANGLE = {"RX", "RY", "RZ", "P", "CP"}


def build_circuit(n: int, ops: Sequence[Op]) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    for name, qubits, theta in ops:
        args = [theta, *qubits] if name in _ANGLE else list(qubits)
        getattr(qc, _METHODS[name])(*args)
    return qc


def statevector(n: int, ops: Sequence[Op]) -> np.ndarray:
    return np.asarray(Statevector.from_instruction(build_circuit(n, ops)).reverse_qargs().data)


def aer_counts(n: int, ops: Sequence[Op], shots: int, seed: int | None = None) -> dict[str, int]:
    qc = build_circuit(n, ops)
    qc.measure_all()
    simulator = AerSimulator()
    result = simulator.run(transpile(qc, simulator, optimization_level=0), shots=shots, seed_simulator=seed).result()
    return {bits[::-1]: int(count) for bits, count in sorted(result.get_counts().items())}


def export_code(n: int, ops: Sequence[Op], shots: int = 1024) -> str:
    lines = [
        '"""Exported from Q-LAB INFINITY.',
        "",
        "Q-LAB lists qubit 0 as the LEFTMOST bit; Qiskit lists it as the RIGHTMOST.",
        "reverse_qargs() and the [::-1] below convert Qiskit output to Q-LAB ordering.",
        "Requires: pip install qiskit qiskit-aer",
        '"""',
        "from qiskit import QuantumCircuit, transpile",
        "from qiskit.quantum_info import Statevector",
        "from qiskit_aer import AerSimulator",
        "",
        f"qc = QuantumCircuit({n})",
    ]
    for name, qubits, theta in ops:
        args = [f"{theta:.12g}", *map(str, qubits)] if name in _ANGLE else list(map(str, qubits))
        lines.append(f"qc.{_METHODS[name]}({', '.join(args)})")
    lines += [
        "",
        "statevector = Statevector.from_instruction(qc).reverse_qargs()",
        'print("Statevector:", statevector.data)',
        "",
        "measured = qc.copy()",
        "measured.measure_all()",
        "simulator = AerSimulator()",
        f"result = simulator.run(transpile(measured, simulator), shots={shots}).result()",
        "counts = {bits[::-1]: n for bits, n in result.get_counts().items()}",
        'print("Counts:", counts)',
        "",
    ]
    return "\n".join(lines)
