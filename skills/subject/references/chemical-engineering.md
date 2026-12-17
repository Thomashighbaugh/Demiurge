# Chemical engineering: balances, transport, and process design

Start with the [subject guide](../subjects/chemical-engineering.md). Use this reference when a lesson balances a process, explains transport or reaction behavior, or designs a separation or control loop. Choose a producer through [lesson design](../../lesson-design/references/representation-choices.md).

## Core stance

Chemical engineering converts raw materials into products safely and economically by combining material and energy balances, thermodynamics, transport, reaction kinetics, and process control. Draw the process boundary and streams first; then apply the governing balance and unit-consistent constitutive model. A flow diagram is a bookkeeping device: every stream needs composition, phase, flow, and conditions, and safety limits belong in the design.

## Worked patterns

### Process flowsheet and overall balance

Draw a small process with feed, product, recycle, and waste streams. Label every stream with components, phase, temperature, pressure, and molar or mass flow, then write overall and component balances. Ask where a recycle changes conversion or separation load.

### Phase equilibrium and separation

For a binary vapor-liquid or extraction case, show T-x-y or y-x behavior and a stage balance. Step a feed through a flash drum or one extraction stage, then ask how a change in pressure or solvent ratio changes the product purity and energy cost.

### Transport and rate-limiting step

Draw a boundary with a driving force (concentration, temperature, or momentum), resistance, and flux. Compare conductive, convective, and diffusive contributions or film versus reaction resistance. Ask which coefficient dominates or what happens if mixing or temperature changes.

### Reactor and control with safety limits

Write the rate law and design or mole balance for a CSTR or PFR, then compare conversion and heat removal under a changed feed. For a control loop, draw the sensor, controller, valve, and manipulated variable; mark the failsafe state and a runaway or overpressure hazard.

## Visual grammar and pitfalls

- Label every stream on a flowsheet with phase, composition basis, flow, temperature, pressure, and units.
- Show control volumes with inputs, outputs, accumulation, generation, and consumption explicitly.
- Use consistent mass versus molar basis in balances; state the conversion when switching.
- Mark operating points, pinch or equilibrium lines, and safety limits on thermodynamic/kinetic plots.
- Distinguish ideal models from real-fluid or nonideal behavior and show where the assumption may fail.

## Source selection

MIT OCW 10.40 Chemical Engineering Thermodynamics provides a rigorous thermodynamics foundation; use a mass-transfer, reaction-engineering, or process-design text chapter for each unit operation. For properties and safety data use a handbook, data sheet, or standard and record temperature, pressure, and source. Do not use an equation of state or equilibrium approximation outside its verified range.

## Final checks

- Are the process boundary and all streams fully specified?
- Do balances use consistent mass/molar and energy units?
- Are thermodynamics and kinetics separated and qualified by conditions?
- Are design safety, failsafe, and hazard limits shown?
- Does the learner predict the effect of changing a flow, pressure, temperature, or recycle?
