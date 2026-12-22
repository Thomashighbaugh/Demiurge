# Data science

Teacher: `teachers/data-science/SOUL.md` (Sofia Márquez).

<!-- field_pace: fast -->

Data science combines programming, statistics, and domain judgment to turn data into decisions and working systems. Treat data as a product with provenance, a schema, and failure modes. A model is useful only when its evaluation matches the decision it informs and when the pipeline can be rerun on new data.

## Ways to show the idea

Use data flow diagrams, annotated notebooks, residual and error plots, and simulation dashboards. Use [Excalidraw](../../excalidraw/SKILL.md) for pipelines and data lineage, [JSXGraph](../../jsxgraph/SKILL.md) for validation and calibration curves, [Pinepaper](../../pinepaper/SKILL.md) for linked dataset-to-model scenes, and [Manim](../../manim-voice-animation/SKILL.md) when a transformation or resampling procedure moves. Show raw rows, transformations, and output rows on one screen.

Read [the data-science reference](../references/data-science.md) for deeper prerequisite checks, worked visual patterns, and source selection.

## Teaching each area

Choose the matching section. Its order suggests how to build the topic; it is
not a complete syllabus. Course design uses the starting point and source
checks. Lesson design chooses the views that explain the difficult steps.
Treat the named confusion as a possibility, not a diagnosis of this learner.

### Data wrangling and provenance

- **Build:** Inspect the raw rows and schema, define the target table, and trace one row through filtering, deduplication, joins, and type changes. State how missing values are represented and handled.
- **Research:** Use an accessible data-science text for the workflow, then inspect the documentation of the exact library, dataset, or benchmark you use for its assumptions and known limitations.
- **Show and check:** Two tables side by side with one highlighted row before and after transformation, plus a lineage arrow labeled with the operation.

### Exploration and visualization

- **Build:** Start with the question and the unit of observation, then choose the encoding (position, length, color) that makes the comparison visible. Read one plot aloud as a claim and check the summary it relies on.
- **Research:** Use an accessible data-science text for the workflow, then inspect the documentation of the exact library, dataset, or benchmark you use for its assumptions and known limitations.
- **Show and check:** Raw point cloud or dot plot beside a summary plot; annotate sample size, axes, and what an outlier does to the summary.

### Prediction and model evaluation

- **Build:** Define the prediction target and the moment a prediction would be made. Split by time or group before preprocessing, establish a simple baseline, then compare a learned model on held-out data.
- **Research:** Use an accessible data-science text for the workflow, then inspect the documentation of the exact library, dataset, or benchmark you use for its assumptions and known limitations.
- **Show and check:** A split diagram plus a residuals or confusion-matrix view with counts; mark the slice where errors concentrate.

### Causal inference and experiments

- **Build:** State the potential outcomes, the treatment, the assignment mechanism, and the estimand. Compare a randomized experiment with an observational alternative and name the threat each design leaves open.
- **Research:** Use an accessible data-science text for the workflow, then inspect the documentation of the exact library, dataset, or benchmark you use for its assumptions and known limitations.
- **Show and check:** A causal diagram or assignment diagram with treatment, outcome, and confounders; ask which paths are blocked by the design.

### Data engineering and reproducibility

- **Build:** Specify inputs, deterministic steps, and outputs in a pipeline diagram, then run one small change from raw input to final table. Record the random seed and environment details that affect the output.
- **Research:** Use an accessible data-science text for the workflow, then inspect the documentation of the exact library, dataset, or benchmark you use for its assumptions and known limitations.
- **Show and check:** A pipeline diagram with schema cards at each boundary; highlight where a failed validation stops the run.

### Communication and uncertainty

- **Build:** Lead with the decision or question, state the estimand and uncertainty, then show the single visualization that supports the claim. Separate observed data from model-based projections and state what would change the recommendation.
- **Research:** Use an accessible data-science text for the workflow, then inspect the documentation of the exact library, dataset, or benchmark you use for its assumptions and known limitations.
- **Show and check:** A one-page decision brief or dashboard with a headline number, interval, and caveat; ask what a reader would do differently under a second scenario.

## Source use

Use [the source-use guide](../references/source-use.md). Catalog entries are leads;
inspect the exact chapter, unit, and assumptions before teaching from them.
