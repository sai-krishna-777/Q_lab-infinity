# REST API

Base URL in local use: `http://localhost:8000`. Interactive documentation: `/api/docs`.
The Swagger page loads its styling from a public CDN, so that one page needs internet access.
All bodies are JSON. Unknown fields are rejected. Errors look like `{"detail": "message"}`.

## Circuit format

```json
{ "num_qubits": 2,
  "ops": [ { "gate": "H", "qubits": [0] },
           { "gate": "CNOT", "qubits": [0, 1] } ] }
```

Gates: `I X Y Z H S T RX RY RZ P CNOT CZ SWAP CP`. `theta` (radians) applies to
`RX RY RZ P CP`. For controlled gates the first qubit is the control.
Qubit 0 is the leftmost bit of every bit string.
Limits: 1 – 10 qubits, 500 operations.

## Endpoints

| Method and path | Extra fields | Returns |
| --- | --- | --- |
| `GET /api/health` | – | status and versions |
| `GET /api/gates?theta=1.57` | – | matrices as `{re, im}` |
| `POST /api/circuit/simulate` | – | `statevector`, `probabilities`, `depth`, `gate_count`, `max_engine_difference` |
| `POST /api/circuit/shots` | `shots` (≤100000), `seed?` | `counts` from Qiskit Aer |
| `POST /api/circuit/export` | `shots?` | `qiskit` source code |
| `POST /api/state/reduced` | `keep` (1 – 4 qubit indices) | `rho`, `purity`, `entropy` |
| `POST /api/measurement/sample` | `qubit`, `basis` (X/Y/Z), `shots?`, `seed?` | `theoretical`, `counts` |
| `POST /api/algorithms/grover` | `num_qubits` (2 – 10), `marked`, `iterations?` | amplitudes and success history |
| `POST /api/algorithms/shor` | `n` (15 – 127), `a`, `seed?` | `success`, `factors`, `period`, `measured`, `message` |
| `POST /api/algorithms/teleport` | `theta`, `phi`, `seed?` | outcomes, states, fidelity |
| `POST /api/algorithms/deutsch-jozsa` | `num_qubits` (1 – 8), `table` of 0/1 | verdict and probabilities |
| `POST /api/algorithms/qft` | `num_qubits` (1 – 8), `input`, `inverse?` | `statevector` |

A Shor attempt can fail for a particular base or sample; that is part of the algorithm and is
reported with `success: false`.

## Research notebook

Requires the header `X-Workspace-Key`: any random string of 16 – 128 characters that you keep.
It is a partition key, not a password system.

| Method and path | Purpose |
| --- | --- |
| `GET /api/experiments` | list |
| `POST /api/experiments` | create `{title, category?, notes?, data?}` |
| `DELETE /api/experiments/{id}` | delete |
| `GET /api/experiments/export?format=csv\|json` | download |

## Example

```bash
curl -X POST http://localhost:8000/api/circuit/shots \
  -H "Content-Type: application/json" \
  -d '{"num_qubits":2,"ops":[{"gate":"H","qubits":[0]},{"gate":"CNOT","qubits":[0,1]}],"shots":1000}'
```

Response (counts vary): `{"counts":{"00":498,"11":502},"shots":1000,"backend":"qiskit-aer simulator"}`

## Using Qiskit directly

```bash
pip install qiskit qiskit-aer
```

Export a circuit from the builder (Qiskit format) and run the file with Python.
No IBM account is required.
