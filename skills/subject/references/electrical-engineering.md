# Electrical engineering: circuits, signals, and systems

Start with the [subject guide](../subjects/electrical-engineering.md). Use this reference when a lesson analyzes a circuit, explains a signal or filter, designs digital logic, or relates a block diagram to measured behavior.

Choose a producer through [lesson design](../../lesson-design/references/representation-choices.md).

## Core stance

Electrical engineering reasons with models of interconnected components and signals. Kirchhoff's laws and component relations give equations; transforms convert differential equations into algebra; digital abstraction trades analog detail for discrete states and timing rules. A waveform without axes, reference polarity, or load conditions is not a measurement.

## Worked patterns

### Label the circuit before solving

Mark nodes, ground, currents, voltage polarities, and component values. Choose node or mesh analysis and show one equation per unknown. Ask what changes if a source is set to zero or a resistor opens; checking a redrawn circuit catches sign and reference errors early.

### Move between time and frequency

For a first-order circuit or filter, write the differential equation and the transfer function, then sketch the step and frequency responses. Label cutoff frequency, time constant, and passband. The graph and equation should predict the same qualitative change when a resistor or capacitor changes.

### Digital timing and state

For a gate or finite-state machine, draw the truth table or state diagram and a timing trace with clock edges. State setup/hold or propagation assumptions explicitly. Ask the learner to trace one input sequence through both the state diagram and the waveform before optimizing the design.

## Visual grammar and pitfalls

- Use clear node labels, ground symbols, and polarity marks; never rely on component position to imply direction.
- Show axes with units and time or frequency scale on every waveform/Bode plot.
- Draw timing diagrams with aligned edges and identify which transition is causal.
- Keep logic levels and voltage ranges consistent across analog and digital diagrams.
- Mark ideal component assumptions and operating limits next to the schematic.

## Source selection

MIT OCW 6.002 Circuits and Electronics and 6.003 Signals and Systems provide worked sequences; All About Circuits gives free textbook explanations. Device data sheets and standards are authoritative for component limits and timing; cite the specific part or standard when quoting a number.

## Final checks

- Are nodes, ground, polarities, and reference directions labeled before the equations?
- Do transient and frequency plots agree with the transfer function and units?
- Are ideal-component, linearity, and timing assumptions stated?
- Does a limiting case or source-zero check confirm the solution?
- Are data-sheet or standard values cited rather than guessed?
