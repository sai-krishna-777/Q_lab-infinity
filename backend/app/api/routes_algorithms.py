"""Algorithm endpoints."""
from __future__ import annotations

import numpy as np
from fastapi import APIRouter

from app.algorithms import deutsch_jozsa, grover, qft, shor, teleportation
from app.api.schemas import DeutschJozsaRequest, GroverRequest, QftRequest, ShorRequest, TeleportRequest
from app.core.errors import QuantumError

router = APIRouter(prefix="/api/algorithms", tags=["algorithms"])


@router.post("/grover")
def run_grover(req: GroverRequest) -> dict:
    return grover.run(req.num_qubits, req.marked, req.iterations)


@router.post("/shor")
def run_shor(req: ShorRequest) -> dict:
    return shor.attempt(req.n, req.a, req.seed)


@router.post("/teleport")
def run_teleport(req: TeleportRequest) -> dict:
    return teleportation.run(req.theta, req.phi, req.seed)


@router.post("/deutsch-jozsa")
def run_deutsch_jozsa(req: DeutschJozsaRequest) -> dict:
    return deutsch_jozsa.run(req.num_qubits, req.table)


@router.post("/qft")
def run_qft(req: QftRequest) -> dict:
    size = 2**req.num_qubits
    if req.input >= size:
        raise QuantumError("Input basis state is out of range")
    vector = np.zeros(size, dtype=complex)
    vector[req.input] = 1
    out = qft.transform(vector, req.inverse)
    return {"statevector": [{"re": float(v.real), "im": float(v.imag)} for v in out]}
