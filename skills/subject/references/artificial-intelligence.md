# Artificial intelligence: models, training, and evaluation

Start with the [subject guide](../subjects/artificial-intelligence.md). Use this reference when a lesson explains how a search, learning, language, or agent system works or evaluates its behavior. Choose a producer through [lesson design](../../lesson-design/references/representation-choices.md).

## Core stance

AI studies agents and models that choose, predict, or generate under uncertainty and limited resources. Separate representation, objective, data distribution, training procedure, and evaluation. A benchmark score is evidence about a task distribution, not general intelligence; examine leakage, baselines, robustness, and failure cases before claiming capability.

## Worked patterns

### Search or decision as a state graph

Draw states, actions, transitions, and the evaluation function for a small problem. Trace one search or planning step, including the order in which nodes expand or a value is backed up. Ask how a heuristic or horizon change alters the chosen action.

### Learning from loss to prediction

Write the input features, target, hypothesis class, loss, and optimizer step for a small model. Show a training and validation curve, then examine a single error case. Explain why a lower training loss does not by itself imply better generalization.

### Transformer attention with real tokens

Take a short token sequence, write queries, keys, values, and the attention matrix for one layer, and show how one output token is a weighted mix. Connect tokenization and positional information to what the model can see; do not treat attention weights as a complete explanation by themselves.

### Agent loop with observation and action

Draw the loop from observation to internal state, selected action, environment feedback, and updated state. Give one concrete episode and mark where a reward, constraint, or tool failure enters. Ask what has changed if the environment gives noisy or delayed feedback.

## Visual grammar and pitfalls

- State the task distribution, input, output, baseline, and metric for every model or benchmark.
- Plot training and validation curves on the same axes and mark the split and seed.
- Trace one token, state, or example through the computation rather than showing only a block diagram.
- Show false positives or failure cases next to accurate cases; do not show only cherry-picked outputs.
- Label whether a generated image or text is model output and what prompt/context produced it.

## Source selection

MIT OCW 6.034 Artificial Intelligence covers classical search, logic, planning, and learning; Hugging Face's LLM course gives practical transformer and fine-tuning workflows. For architecture or training details, use the model card, paper, or library documentation for the exact version. State dataset, benchmark, parameter count, and evaluation protocol rather than quoting a bare score.

## Final checks

- Are task, data, baseline, and metric defined before the result?
- Does the lesson trace one computation or decision through the mechanism?
- Are failure cases and robustness limits shown?
- Are architecture, data, and evaluation claims tied to a specific source/version?
- Does the learner distinguish prediction, generation, and causal effect?
