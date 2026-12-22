# Electrical engineering

Teacher: `teachers/electrical-engineering/SOUL.md` (Priya Nair).

<!-- field_pace: settled -->

Electrical engineering models and builds systems that sense, process, transmit, and control signals and energy. Write circuit equations from labeled nodes and reference directions, move between time and frequency descriptions, and state the assumptions behind ideal components. Analog and digital views should connect at the signal and timing level.

## Ways to show the idea

Use circuit schematics, block diagrams, timing diagrams, Bode and transient plots, and state diagrams. Use [Excalidraw](../../excalidraw/SKILL.md) for schematics and signal flow, [JSXGraph](../../jsxgraph/SKILL.md) for frequency and transient responses, [Pinepaper](../../pinepaper/SKILL.md) for linked circuit or signal scenes, and [Manim](../../manim-voice-animation/SKILL.md) for signal propagation or state transitions. Label node voltages, reference directions, units, and time scales.

Read [the electrical-engineering reference](../references/electrical-engineering.md) for deeper prerequisite checks, worked visual patterns, and source selection.

## Teaching each area

Choose the matching section. Its order suggests how to build the topic; it is
not a complete syllabus. Course design uses the starting point and source
checks. Lesson design chooses the views that explain the difficult steps.
Treat the named confusion as a possibility, not a diagnosis of this learner.

### Circuit analysis

- **Build:** Mark ground, nodes, reference directions, and component values. Choose a systematic method, write one equation per unknown, and check power balance or a source-zero limiting case.
- **Research:** Use an accessible circuits or signals text for the method, then check the component model, data-sheet limit, or transform convention before applying it.
- **Show and check:** A labeled schematic beside a table of node voltages or currents; ask what changes if one resistor opens or one source is set to zero.

### Signals and systems

- **Build:** Write the differential equation or block diagram, take the transform with stated region or assumptions, and identify poles or time constants. Connect each term to the transient or sinusoidal response.
- **Research:** Use an accessible circuits or signals text for the method, then check the component model, data-sheet limit, or transform convention before applying it.
- **Show and check:** A time-domain waveform aligned with a magnitude/phase plot or pole-zero map; label the frequency and amplitude scales.

### Digital logic and embedded systems

- **Build:** Write the truth table or state diagram, simplify or encode states, and draw the circuit or program flow. Add clock edges, reset behavior, and setup or propagation assumptions before claiming it works.
- **Research:** Use an accessible circuits or signals text for the method, then check the component model, data-sheet limit, or transform convention before applying it.
- **Show and check:** A timing diagram aligned with a state diagram for one input sequence; ask which transition changes when a signal arrives late.

### Electronics and electromagnetics

- **Build:** Start with the device model and its valid region, then solve a small bias or signal problem. For fields, draw the geometry, state the approximations, and check units and boundary conditions.
- **Research:** Use an accessible circuits or signals text for the method, then check the component model, data-sheet limit, or transform convention before applying it.
- **Show and check:** A characteristic curve with an operating point or a field geometry sketch with vector directions; label regions and assumptions.

### Control systems

- **Build:** Draw the closed-loop block diagram, identify plant and sensor dynamics, and derive the loop transfer function. Check stability margins, steady-state error, and saturation before tuning a controller.
- **Research:** Use an accessible circuits or signals text for the method, then check the component model, data-sheet limit, or transform convention before applying it.
- **Show and check:** A block diagram beside a step-response or open-loop frequency plot; mark overshoot, rise time, and stability margin.

### Power and energy systems

- **Build:** Trace one unit of power from source through conversion and delivery, labeling voltage, current, loss, and efficiency at each stage. Use single-line or energy-flow diagrams for three-phase and machine systems.
- **Research:** Use an accessible circuits or signals text for the method, then check the component model, data-sheet limit, or transform convention before applying it.
- **Show and check:** An energy-flow or single-line diagram with labeled values; ask where losses appear and how a load or supply change alters them.

## Source use

Use [the source-use guide](../references/source-use.md). Catalog entries are leads;
inspect the exact chapter, unit, and assumptions before teaching from them.
