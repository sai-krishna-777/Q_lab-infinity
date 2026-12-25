"""Request models. Every numeric input is bounded so a request cannot exhaust the server."""
from __future__ import annotations

import json
import math
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.config import MAX_OPS, MAX_QUBITS, MAX_SHOTS
from app.quantum import gates

GateName = Literal["I", "X", "Y", "Z", "H", "S", "T", "RX", "RY", "RZ", "P", "CNOT", "CZ", "SWAP", "CP"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class GateOp(Strict):
    gate: GateName
    qubits: list[int] = Field(min_length=1, max_length=2)
    theta: float = 0.0

    @field_validator("theta")
    @classmethod
    def finite(cls, value: float) -> float:
        if not math.isfinite(value):
            raise ValueError("theta must be finite")
        return value


class CircuitRequest(Strict):
    num_qubits: int = Field(ge=1, le=MAX_QUBITS)
    ops: list[GateOp] = Field(default_factory=list, max_length=MAX_OPS)

    @model_validator(mode="after")
    def check_wiring(self) -> "CircuitRequest":
        for op in self.ops:
            arity = 2 if op.gate in gates.TWO_GATES else 1
            if len(op.qubits) != arity or len(set(op.qubits)) != arity:
                raise ValueError(f"{op.gate} needs {arity} distinct qubit(s)")
            if any(not 0 <= q < self.num_qubits for q in op.qubits):
                raise ValueError("A gate refers to a qubit that does not exist")
        return self

    def tuples(self) -> list[tuple[str, list[int], float]]:
        return [(op.gate, op.qubits, op.theta) for op in self.ops]


class ShotsRequest(CircuitRequest):
    shots: int = Field(default=1024, ge=1, le=MAX_SHOTS)
    seed: int | None = Field(default=None, ge=0, le=2**31 - 1)


class ReducedRequest(CircuitRequest):
    keep: list[int] = Field(min_length=1, max_length=4)


class MeasureRequest(ShotsRequest):
    qubit: int = Field(ge=0, lt=MAX_QUBITS)
    basis: Literal["X", "Y", "Z"] = "Z"


class GroverRequest(Strict):
    num_qubits: int = Field(ge=2, le=MAX_QUBITS)
    marked: list[int] = Field(min_length=1, max_length=64)
    iterations: int | None = Field(default=None, ge=0, le=100)


class ShorRequest(Strict):
    n: int = Field(ge=15, le=127)
    a: int = Field(ge=2, le=126)
    seed: int | None = Field(default=None, ge=0, le=2**31 - 1)


class TeleportRequest(Strict):
    theta: float = Field(ge=0, le=math.pi)
    phi: float = Field(ge=0, le=2 * math.pi)
    seed: int | None = Field(default=None, ge=0, le=2**31 - 1)


class DeutschJozsaRequest(Strict):
    num_qubits: int = Field(ge=1, le=8)
    table: list[int] = Field(min_length=2, max_length=256)


class QftRequest(Strict):
    num_qubits: int = Field(ge=1, le=8)
    input: int = Field(ge=0, lt=256)
    inverse: bool = False


class ExperimentIn(Strict):
    title: str = Field(min_length=1, max_length=200)
    category: str = Field(default="general", max_length=50)
    notes: str = Field(default="", max_length=10_000)
    data: dict[str, Any] = Field(default_factory=dict)

    @field_validator("data")
    @classmethod
    def small(cls, value: dict[str, Any]) -> dict[str, Any]:
        try:
            encoded = json.dumps(value, allow_nan=False)
        except (ValueError, RecursionError) as exc:
            raise ValueError("data must be plain finite JSON") from exc
        if len(encoded) > 50_000:
            raise ValueError("data is larger than 50 kB")
        return value
