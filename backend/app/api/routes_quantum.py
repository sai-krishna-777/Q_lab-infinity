"""Circuit, state, measurement and export endpoints."""
from __future__ import annotations

import numpy as np
import qiskit
import qiskit_aer
from fastapi import APIRouter

from app.api.schemas import CircuitRequest, MeasureRequest, ReducedRequest, ShotsRequest
from app.core.config import VERSION
from app.core.errors import QuantumError
from app.quantum import density, gates, measurement, qiskit_engine, state

router = APIRouter(prefix="/api", tags=["quantum"])


def _complex_list(values: np.ndarray) -> list[dict[str, float]]:
    return [{"re": float(v.real), "im": float(v.imag)} for v in values]


@router.get("/health")
def health() -> dict:
    return {"status": "ok", "version": VERSION, "qiskit": qiskit.__version__, "qiskit_aer": qiskit_aer.__version__}


@router.get("/gates")
def gate_list(theta: float = np.pi / 2) -> dict:
    if not np.isfinite(theta):
        raise QuantumError("theta must be finite")
    return {
        name: [_complex_list(row) for row in gates.matrix(name, theta)]
        for name in (*gates.SINGLE_GATES, *gates.TWO_GATES)
    }


@router.post("/circuit/simulate")
def simulate(req: CircuitRequest) -> dict:
    """Simulate with both NumPy and Qiskit and report how far apart they are."""
    ops = req.tuples()
    ours = state.run(req.num_qubits, ops)
    theirs = qiskit_engine.statevector(req.num_qubits, ops)
    return {
        "statevector": _complex_list(theirs),
        "probabilities": state.probabilities(theirs).tolist(),
        "depth": state.depth(req.num_qubits, ops),
        "gate_count": len(ops),
        "engine": "qiskit",
        "max_engine_difference": float(np.max(np.abs(ours - theirs))),
    }


@router.post("/circuit/shots")
def shots(req: ShotsRequest) -> dict:
    """Shot-based sampling with Qiskit Aer (simulator, not hardware)."""
    return {
        "counts": qiskit_engine.aer_counts(req.num_qubits, req.tuples(), req.shots, req.seed),
        "shots": req.shots,
        "backend": "qiskit-aer simulator",
    }


@router.post("/circuit/export")
def export(req: ShotsRequest) -> dict:
    return {"qiskit": qiskit_engine.export_code(req.num_qubits, req.tuples(), req.shots)}


@router.post("/state/reduced")
def reduced(req: ReducedRequest) -> dict:
    vector = state.run(req.num_qubits, req.tuples())
    rho = density.reduced_density_matrix(vector, req.keep)
    return {
        "rho": [_complex_list(row) for row in rho],
        "purity": density.purity(rho),
        "entropy": density.von_neumann_entropy(rho),
    }


@router.post("/measurement/sample")
def measure(req: MeasureRequest) -> dict:
    vector = state.run(req.num_qubits, req.tuples())
    probs = measurement.qubit_probabilities(vector, req.qubit, req.basis)
    counts = measurement.sample(probs, req.shots, req.seed)
    return {"theoretical": probs.tolist(), "counts": counts.tolist(), "shots": req.shots, "basis": req.basis}
