"""Write random circuits and their Qiskit statevectors for the TypeScript parity tests.

Run from the backend folder:  python scripts/generate_fixtures.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.quantum import gates, qiskit_engine  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "frontend" / "tests" / "fixtures" / "qiskit-parity.json"


def main() -> None:
    rng = np.random.default_rng(2026)
    cases = []
    for index in range(60):
        n = 1 + index % 6
        names = [*gates.SINGLE_GATES, *(gates.TWO_GATES if n > 1 else ())]
        ops = []
        for _ in range(24):
            name = str(rng.choice(names))
            arity = 2 if name in gates.TWO_GATES else 1
            qubits = [int(q) for q in rng.choice(n, size=arity, replace=False)]
            theta = round(float(rng.uniform(-np.pi, np.pi)), 12) if name in gates.ANGLE_GATES else 0.0
            ops.append((name, qubits, theta))
        vector = qiskit_engine.statevector(n, ops)
        cases.append({
            "numQubits": n,
            "ops": [{"gate": g, "qubits": q, "theta": t} for g, q, t in ops],
            "depth": qiskit_engine.build_circuit(n, ops).depth(),
            "statevector": [[round(float(v.real), 12), round(float(v.imag), 12)] for v in vector],
        })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(cases, separators=(",", ":")))
    print(f"Wrote {len(cases)} cases to {OUT}")


if __name__ == "__main__":
    main()
