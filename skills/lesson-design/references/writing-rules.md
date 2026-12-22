# Writing rules for Demiurge lessons

The lesson-builder follows these rules; the lesson-reviewer and prose linter
enforce them. Adapted from sasajib/principles-first writing-rules.md (MIT),
reworked for Demiurge's interactive lesson model.

## 1. The lesson is not a worksheet

- Block purposes name content ("Why the first channel is usually wrong"),
  never the template slot ("The principle", "Walkthrough").
- Explanations are prose. Bullets only for genuine lists (steps in order,
  a checklist the learner will reuse, a summary). A list of reasons becomes
  a paragraph that argues them.
- No meta-commentary. The lesson never narrates itself ("in this lesson we
  will", "as mentioned earlier", "let's explore"). The opening may state
  what the learner will be able to do; nothing else announces itself.
- No recap endings. A block ends by landing its point or bridging to the
  next idea. The only recap is the glossary.
- Citations are invisible. Name a person or study inline only when the name
  carries information. Never "according to a study", never a URL in prose.
  Every claim is recorded in the lesson's sources.

## 2. Concrete before abstract

- Open every concept with a specific situation, then the intuition, then the
  formal statement or procedure, then a worked example with intermediate
  states, then where it breaks. Never definition first.
- At least two examples per principle, from different domains or sources,
  at least one real with real numbers.
- Numbers and quotes come from sources. If a number is illustrative, say so.
  Never present an invented figure as a finding.

## 3. Banned vocabulary (lint-counted, limit 1 per 1000 words)

delve, tapestry, nuanced, multifaceted, testament, pivotal, underscore (verb),
foster, navigate (metaphor), paramount, synergy, robust, leverage (verb),
transformative, holistic, embark, realm, landscape (metaphor), cornerstone,
comprehensive, seamlessly, empower, crucial, vital, utilize, unlock, harness,
showcase, vibrant, game-changer, elevate, journey (metaphor), ever-evolving,
in today's world, a world where.

## 4. Banned constructions (lint-counted, limit 0)

- Not X but Y, not just X but Y, it's not X it's Y (decorative split).
- Staged openers: let's dive in, let's explore, here's the thing, the
  truth is, honestly, real talk, here's what you need to know.
- Filler scaffolding: it is important to note, it's worth noting, as we
  can see, as mentioned earlier, in other words (restatement), at the end
  of the day, in essence, in summary, in conclusion, first and foremost,
  it goes without saying.
- Arguing with no one: to be clear, don't get me wrong, I'm not saying,
  some might say, you might think ... but.
- Deep-sounding sayings: the real question is, at its core, what really
  matters, the heart of the matter.

## 5. Hedges (lint-counted, limit 3 per 1000 words)

quite, rather, somewhat, essentially, basically, generally, typically,
usually, possibly, potentially, arguably, presumably, seemingly, apparently,
in a sense, to some extent. Keep a hedge that carries real uncertainty;
cut the ones that only soften.

## 6. Mechanics

- Em and en dashes: at most 4 per lesson. Use comma, colon, full stop, or
  parentheses instead.
- Bold only for a term on first definition. Never for emphasis.
- Forced triads: three parallel items only when the meaning has three parts.
- Sentence rhythm: never three consecutive sentences within three words of
  the same length.
- Person: "you" for the learner. "We" only when learner and teacher act
  together in a walkthrough. Never "I".
- Contractions are fine. Write like a knowledgeable colleague at a whiteboard.

## 7. Compression

- Explain each idea once. If an example made the point, do not restate it.
- A paragraph that restates the previous paragraph in different words is cut.

## 8. Pre-flight (builder runs, reviewer runs again)

- lint_prose.py reports 0 errors
- No template-slot block purposes; purposes name content
- Opens with a specific situation, not a definition
- Two or more examples per principle, at least one real with real numbers
- No block ends on a recap; no meta-commentary
- Every claim with a number or name is in the lesson's sources
- Terminology matches earlier lessons in the course
