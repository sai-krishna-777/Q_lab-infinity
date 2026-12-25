# User guide

Navigation is on the left on large screens. On phones use the bottom bar or the menu button.

## Learn

- **Fundamentals:** pick a lesson, choose Beginner, Intermediate or Advanced, try the lab,
  then take the quiz. Home shows your progress (stored in this browser).
- **Quantum Physics:** move the sliders; graphs are recomputed from the equations shown.
- **Mathematics Laboratory:** type entries such as `1`, `-0.5`, `i` or `1+2i` into the calculators.

## Experiment

- **Simulator:** set θ and φ or choose a named state, apply gates, and watch the Bloch sphere.
  Drag to rotate; zoom with the wheel, pinch or buttons.
- **Gates:** choose a gate and input state, compare before and after, then apply or undo.
- **Circuits:** drag a gate to a wire, or tap the gate and then a slot. For a two-qubit gate tap
  the control slot and then the target wire. Tap a placed gate to edit or delete it.
  Use the column slider to execute step by step. Export to Qiskit or OpenQASM, or save and
  import JSON. *Verify with Qiskit* and *Run on Qiskit Aer* need the backend.
- **Entanglement:** prepare two qubits and read off purity and entropy of each half.
  Run a CHSH test; values above 2 cannot come from a local hidden-variable model.
- **Measurement:** choose a basis, measure once to see collapse, or run many shots and compare
  the histogram with theory.
- **Algorithms:** use the step controls (first, back, play, next, last).

## Record

In **Research Hub → Research notebook** write observations, attach data from the labs with
*Save to notebook*, export CSV or JSON, and optionally copy entries to the server.
Clearing the browser's site data removes the browser copy, so export what you want to keep.

## Reading results correctly

- Probabilities are exact calculations; histograms are random samples and fluctuate by about
  1/√shots.
- An entangled qubit on its own has a Bloch vector shorter than 1: it is in a mixed state.
- Nothing here runs on quantum hardware.
