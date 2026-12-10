---
name: semantic-tree
description: Decompose a broad or vague topic into a hierarchical semantic tree before planning a course, so the route covers the subject instead of one corner of it.
---

# Semantic tree

Use this skill at the start of course design, before research and before writing
`course.json`, whenever the request names a broad topic, a field, or something
vague such as "teach me machine learning" or "help me understand economics".

A semantic tree is a hierarchical ordering of concepts: the top level is the
territory the subject covers, the leaves are ideas a single lesson can teach.
Building it first is what turns a vague request into a route with a beginning, a
middle, and an end that can be checked for gaps.

## Build the tree

1. Name the subject as the learner asked for it, then name the field that owns
   it. If the request is a capability ("predict prices") rather than a field,
   name the field that decides correctness.
2. Write the top-level branches. Each is a major division a practitioner would
   recognize, not a chapter you invented to fill space.
3. Descend until a node is teachable in one lesson. Stop there; do not build a
   syllabus.
4. Disambiguate with parentheses when a label is ambiguous in the field, such as
   `Regression(Statistics)` or `Attention(Deep_Learning)`.
5. Keep every entry one word or phrase. First letter uppercase, spaces become
   underscores, four spaces per level.

```markdown
- Machine_Learning
    - Supervised_Learning
        - Classification
            - Logistic_Regression
        - Regression
            - Linear_Regression
    - Unsupervised_Learning
        - Clustering
            - K-Means
    - Evaluation
        - Classification_Metrics
            - Precision_And_Recall
```

## Check the tree

```bash
python3 skills/semantic-tree/scripts/semantic_tree.py tree.md --normalise
python3 skills/semantic-tree/scripts/semantic_tree.py tree.md --course course.json
```

The first command rewrites the file in canonical form and rejects duplicate
labels, skipped levels, spaces in labels, and trees too small to be teachable.
The second checks that every top-level branch appears as a chapter of the planned
course and that no chapter is absent from the tree; it exits non-zero when a
branch is uncovered.

Store the finished tree beside the course as `semantic-tree.md`. When the plan
changes, re-run the coverage check rather than trusting the earlier result.

## Use it in the plan

- Every top-level branch becomes a chapter, or a chapter plus an explicit reason
  why it is out of scope for the agreed depth and lesson budget.
- Every leaf is a candidate topic. A leaf the plan omits is fine; an omission
  nobody decided is a coverage gap.
- The first topic is still the course overview (see course-design): the tree is
  the route, not the first lesson.
- If the learner asks for one leaf, do not build the whole tree; answer locally.
  The tree is for courses, not for bounded questions.
