# Statistics: variation, design, and inference

Start with the [subject guide](../subjects/statistics.md). Use this reference when a lesson interprets a dataset, chooses a test or estimator, or explains why a confidence interval or p-value means what it does.

Choose a producer through [lesson design](../../lesson-design/references/representation-choices.md).

## Core stance

Statistics is not a ceremony for turning data into certainty. It is a collection of arguments about variability: what would differ if the study were repeated, which model connects the sample to the population, and how a decision procedure behaves under assumptions. A number without its estimand, sampling scheme, and uncertainty is not an inference.

## Worked patterns

### From a question to an estimand

State the population, unit, treatment or exposure, outcome, and comparison before computing. Ask whether the target is a mean, proportion, difference, effect, or prediction. Then decide whether the study is experimental or observational; the design constrains the causal claim independent of the analysis.

### Simulate before formalizing

Show one sample, then repeat the sampling process in a small simulation to display the sampling distribution. Ask what changes when n grows or when the population is skewed. Formal standard errors and central-limit arguments should explain the picture the learner already sees.

### Intervals, tests, and decisions

Draw a confidence interval as an interval of compatible values produced by a procedure with a stated long-run coverage, not as the probability that a fixed parameter lies in a given interval. For a hypothesis test, show the null model, test statistic, and tail area; then separate statistical significance from practical importance.

## Visual grammar and pitfalls

- Show raw points or a dot plot before a box plot or bar chart; pair every summary with the sample size.
- Draw the population-to-sample process as a named object, not an abstract arrow.
- For intervals, show coverage by repeatedly simulating intervals rather than showing one unexplained error bar.
- Label axes with units and transformations; do not truncate a frequency axis without saying so.
- Distinguish a distribution of observations from a sampling distribution of a statistic.

## Source selection

Use OpenIntro Introduction to Modern Statistics for applied reasoning and simulation, OpenStax Introductory Statistics 2e for a gentle sequence, and MIT 18.650 for a rigorous treatment of estimation and testing. Check the exact definition of interval, standard error, and test in the source before quoting it.

## Final checks

- Are the population, unit, estimand, and comparison explicit?
- Does every plot name the statistic, sample size, and type of variation?
- Is an interval's coverage or a test's null model explained before the p-value?
- Are model assumptions checked or stated as limitations?
- Does the learner distinguish association from causation and significance from importance?
