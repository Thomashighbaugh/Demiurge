# Economics: mechanisms, graphs, and evidence

Start with the [subject guide](../subjects/economics.md). Use this reference
when a lesson needs to connect a model to a graph, work through a policy
comparison, or interpret data. Choose tools through
[lesson design](../../lesson-design/references/representation-choices.md).

## Develop a choice before drawing its curve

Give the decision maker a few feasible alternatives and a constraint. Work
through their consequences before introducing the general rule. To distinguish
sunk cost from opportunity cost, compare a nonrefundable ticket with a resalable
ticket. Explain which consequence changes when the choice changes.

For a new quantitative relation, calculate a few values and map each to its
point on the graph. Label axes, units, and held-constant conditions. Show a
movement along a fixed curve separately from a shift caused by a changed
condition. Keep the original curve visible and explain why the new intersection
answers the economic question. Use [JSXGraph](../../jsxgraph/SKILL.md)
when the changed condition must update the curve, intersection, and numeric
choice together. Its output remains conditional on the model.

## Explain adjustment over time

Start from a stock at a date and the flows that change it over a period.
Write one update, work one period, and then extend the sequence. Keep accounting
identities separate from assumptions about behavior. For debt, inventories,
or population, connect the stock-flow diagram to the time series using the
same units and time step.

Use [Excalidraw](../../excalidraw/SKILL.md) for the fixed stock-flow map.
Use JSXGraph for linked quantitative time plots and Pinepaper when the
stock-flow scene itself needs inspection. Use
narrated motion to explain a lag or feedback loop. Use a simulation to
compare a rule, initial state, or response parameter. Explain an unstable or
unexpected result from the update rule. Do not call a smooth model path a
forecast without evidence about its assumptions and fit.

## Make strategic dependence visible

For simultaneous choices, use a payoff table and explain one player's best
response while holding the other player's choice fixed. Then reverse the
perspective. This gives equilibrium a reason before giving it a name.

For sequential choices, use a tree with timing and information marked. Keep
unknown information distinct from an unavailable action. Change commitment,
information, or a payoff and recompute the choices. Use motion when the order
of decisions is the difficulty; use a still when comparison needs time.

## Explain what an estimate can establish

Name the outcome, population, treatment or exposure, comparison group, and time
window. Compare a randomized offer with an observational wage difference.
Explain which alternative causes the design addresses and which remain.
Translate a coefficient into units and a concrete comparison before discussing
statistical uncertainty or policy meaning.

Use data plots for observed patterns, a study diagram for selection, and a
simulation for a stated confounding mechanism. Label causal arrows as
assumptions. A moving arrow cannot establish causation. Inspect the original
study's methods, data definitions, missingness, and identification argument;
a title or abstract is not enough.

## Keep distribution and physical quantities visible

In a policy comparison, show the total and the groups who gain or pay. Explain
the welfare criterion before calling one outcome better. Transfers should
balance when the model says they do; statutory responsibility may differ from
economic incidence.

For environmental or resource questions, connect physical stocks and flows to
the economic decision. Keep physical units distinct from prices. For finance,
connect each discounted amount to its dated cash flow. Graphs and equations
belong in these lessons whenever they explain the mechanism, even when the
course is not labeled mathematics.

## Research the model and the observation separately

`openstax-economics` and `core-economy` are introductory catalog leads. Inspect
the relevant section before adopting its assumptions. For real series, inspect
the provider's definitions, units, frequency, coverage, adjustments, and
revisions; FRED, BLS, and BEA are possible routes for US data. For a causal
claim, inspect the original study. For an institutional or historical claim,
use dated records and the relevant scholarship.

Use Nadia's voice throughout. A mathematical bridge should return to the same
economic quantity and question. A historical bridge should preserve source
limits instead of supplying an imagined motive.

## Source and failure checks

Use OpenStax Principles of Economics 3e and CORE Econ for models and data; record units, real versus nominal values, and the period. Distinguish a comparative-static prediction from an empirical estimate, and label the identification strategy for any causal claim.

- State who chooses, the feasible alternatives, and what is held constant.
- Check that a shift in a curve is caused by a named shock, not a price change along the same curve.
- Separate equilibrium as a solution concept from a forecast about the world.
- Show distributional consequences when evaluating efficiency or policy.
