# Architecture

## Overview

```
Browser                                     Server (optional for most labs)
┌───────────────────────────────┐           ┌──────────────────────────────┐
│ pages / features / components │           │ FastAPI  app/api             │
│ visualizations (Three, SVG)   │  /api/*   │ app/quantum (NumPy, Qiskit)  │
│ src/quantum  statevector      │ ───────▶  │ app/algorithms               │
│ services: LocalStorage, API   │           │ app/services (SQLite)        │
└───────────────────────────────┘           └──────────────────────────────┘
```

The interactive labs compute in the browser, so sliders respond immediately and the app
stays usable offline from the server. The backend provides Qiskit/Aer execution, an
independent check of the browser engine, algorithm endpoints and persistent notes.

## Frontend (`frontend/src`)

| Folder | Contents |
| --- | --- |
| `quantum/` | Complex numbers, linear algebra, gates, states, density matrices, measurement, circuits, FFT, 1D physics, algorithms. No React imports |
| `visualizations/` | Bloch sphere (React Three Fiber, lazy loaded), amplitude bars, phase dials, density heat map |
| `features/` | Lessons, algorithm demos, physics modules, calculators, notebook, progress |
| `pages/` | One lazy-loaded page per navigation section |
| `components/` | Layout, controls, charts, quiz, circuit diagram, error boundary |
| `services/` | LocalStorage store, downloads, typed API client |
| `types/` | Data shapes shared between UI, storage and API |
| `hooks/`, `styles/` | Sizing and animation hooks; Tailwind styles |

## Backend (`backend/app`)

| Module | Contents |
| --- | --- |
| `core/` | Settings, limits, error handlers |
| `quantum/` | Gate matrices, statevector, measurement, density matrices, Qiskit adapter |
| `algorithms/` | Grover, Shor, teleportation, Deutsch–Jozsa, QFT |
| `api/` | Pydantic schemas and routes |
| `services/` | SQLite experiment store |

## Conventions

- **Qubit order:** qubit 0 is the most significant bit. Qiskit is little-endian, so results are
  converted with `reverse_qargs()` and reversed bit strings.
- **Rotations:** `R_k(θ) = exp(−iθσ_k/2)`.
- **QFT:** `|x⟩ → N^(-1/2) Σ_y exp(2πixy/N) |y⟩`.
- **Entropy:** base 2.

## Correctness strategy

1. Unit tests for unitarity, normalisation, Born rule, collapse, partial trace, entropy and
   each algorithm against its analytic result.
2. Parity fixtures: `backend/scripts/generate_fixtures.py` records Qiskit statevectors for
   random circuits; the TypeScript engine must reproduce them.
3. `/api/circuit/simulate` returns the largest difference between the NumPy and Qiskit results.

The TypeScript and Python engines are separate implementations. Change both, then run both
test suites.

## Security

- All request bodies are validated and bounded; bodies over 256 KB are refused.
- Unexpected errors are logged and reported only as "Internal server error".
- SQL is parameterised; workspace keys are stored hashed; CSV cells that look like formulas
  are neutralised.
- Static file serving is confined to the build folder.
- There is **no authentication or rate limiting**. Add both before storing anything sensitive
  or running a busy public service.
