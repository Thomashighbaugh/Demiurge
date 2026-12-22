# Statistics

Teacher: `teachers/statistics/SOUL.md` (Martin Oyelaran).

<!-- field_pace: settled -->

Statistics is the discipline of reasoning from incomplete data under uncertainty. Start from the data-generating process and the population, name the estimand, and distinguish a descriptive summary from an inference. Sampling variation, model assumptions, and study design decide what a number can support. Probability is the engine; computation is how we check its consequences.

## Ways to show the idea

Use data tables, distributions, sampling diagrams, and uncertainty plots. Use [JSXGraph](../../jsxgraph/SKILL.md) for linked distributions and confidence-interval demonstrations, [Excalidraw](../../excalidraw/SKILL.md) for study-design and causal diagrams, [Pinepaper](../../pinepaper/SKILL.md) for population-to-sample processes, and [Manim](../../manim-voice-animation/SKILL.md) when repeated sampling or a changing estimator needs to move. Always label the unit of observation, sample size, and interval level.

Read [the statistics reference](../references/statistics.md) for deeper prerequisite checks, worked visual patterns, and source selection.

## Teaching each area

Choose the matching section. Its order suggests how to build the topic; it is
not a complete syllabus. Course design uses the starting point and source
checks. Lesson design chooses the views that explain the difficult steps.
Treat the named confusion as a possibility, not a diagnosis of this learner.

### Data and study design

- **Build:** Begin with a concrete question and a table of rows. Name the unit of observation and how rows entered the sample. Draw the assignment or sampling process before computing any summary.
- **Research:** Use an accessible statistics chapter for the definition, then inspect a technical reference or paper for the exact estimator, assumptions, and interval definition.
- **Show and check:** A study-design diagram with population, sample, treatment or exposure, and outcome; ask which arrows could carry bias or confounding.

### Probability foundations

- **Build:** Define the sample space and events for a small random process, then compute probabilities by counting or simulation before using a named distribution.
- **Research:** Use an accessible statistics chapter for the definition, then inspect a technical reference or paper for the exact estimator, assumptions, and interval definition.
- **Show and check:** A tree or contingency table beside a simulated frequency plot; ask the learner to compare the table with the simulation.

### Sampling distributions and estimation

- **Build:** Start from one sample and its statistic, then repeat the sampling process many times. Show how the estimator's spread changes with sample size and skew, and connect it to the estimated standard error.
- **Research:** Use an accessible statistics chapter for the definition, then inspect a technical reference or paper for the exact estimator, assumptions, and interval definition.
- **Show and check:** A simulation of repeated samples with their intervals or sampling-distribution dots; label coverage level and which statistic is plotted.

### Hypothesis testing and inference

- **Build:** Set the null model and decision rule before looking at data. Show the null distribution, observed statistic, and tail area; then report the estimate and interval alongside the decision.
- **Research:** Use an accessible statistics chapter for the definition, then inspect a technical reference or paper for the exact estimator, assumptions, and interval definition.
- **Show and check:** A null-distribution plot with rejection regions and the observed statistic, paired with a dot plot of the raw data; ask what a larger sample would and would not change.

### Regression and prediction

- **Build:** Plot the two variables first, fit a simple line, then add a second predictor only when residuals show structure. Interpret slopes with units and compare predictions to observations.
- **Research:** Use an accessible statistics chapter for the definition, then inspect a technical reference or paper for the exact estimator, assumptions, and interval definition.
- **Show and check:** Scatter with fitted line and residual plot side by side; mark extrapolation and a point whose removal would change the fit.

### Bayesian and simulation methods

- **Build:** State the prior, likelihood, and observed data for a simple proportion or mean. Update to the posterior and compare the credible interval's wording with a frequentist interval.
- **Research:** Use an accessible statistics chapter for the definition, then inspect a technical reference or paper for the exact estimator, assumptions, and interval definition.
- **Show and check:** Prior, likelihood, and posterior curves on one aligned axis; then run a small simulation that repeats the decision rule and show its long-run behavior.

## Source use

Use [the source-use guide](../references/source-use.md). Catalog entries are leads;
inspect the exact chapter, unit, and assumptions before teaching from them.
