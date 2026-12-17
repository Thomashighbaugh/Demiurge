# Data science: pipelines, evaluation, and decisions

Start with the [subject guide](../subjects/data-science.md). Use this reference when a lesson moves from raw data to a model, evaluates predictions, or turns an analysis into a decision.

Choose a producer through [lesson design](../../lesson-design/references/representation-choices.md).

## Core stance

Data science is experimental and operational. Cleaning choices, join keys, leakage, and target definitions are modeling decisions because they change what the model can learn. Reproducibility is part of the claim: a result you cannot rerun from raw inputs is a story, not a result. Prefer simple baselines and honest error analysis to a sophisticated model with unexplained failures.

## Worked patterns

### Trace one row from raw to feature

Take a real row through ingestion, cleaning, transformation, and modeling. Name each join key, missing-value rule, unit conversion, and label. Show the resulting row beside the original so the learner can see how an accidental leak or a shifted unit would enter.

### Split before you model

Draw the train/validation/test split and the time boundary before fitting anything. For temporal or grouped data, show how a random split leaks the future or the same entity. Compare a naive baseline with any learned model on the same holdout.

### Error analysis is the lesson

Stratify residuals or false positives by subgroup, segment, and feature range. Ask which errors a user would experience and how costly they are. A histogram of residuals is not analysis until the lesson names the slices where the model fails and what data would help.

## Visual grammar and pitfalls

- Draw the data lineage graph with source, transformations, and output before the model box.
- Show raw data rows in a table beside the transformed table for at least one example.
- Plot predictions against truth with a diagonal reference and label axes in original units.
- Display confusion matrices and calibration curves with counts, not only percentages.
- Mark simulated or illustrative data as such; never make a synthetic chart look like observed evidence.

## Source selection

R for Data Science covers practical wrangling and visualization; the Python Data Science Handbook covers Python tooling; Computational and Inferential Thinking from Data 8 connects inference and computation. Library documentation is the authority for API arguments and defaults; check it for the installed version rather than relying on memory.

## Final checks

- Can the learner trace one row through every transformation?
- Are train, validation, and test splits drawn and leakage checked?
- Is a baseline shown next to the model on the same data?
- Does error analysis name a concrete failure slice and its consequence?
- Are code, random seeds, and data provenance enough to rerun the result?
