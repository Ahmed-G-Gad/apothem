# Technique Selection and Build Rules

Reference for the [`prompt-engineering`](../SKILL.md) skill, also read by
`skills/prompt-architect/SKILL.md`. It holds which technique fits which need, the section
template, the structural rules, the long-context layout, and what an agentic prompt adds.

## Contents

- [Techniques](#techniques)
- [Selecting and Combining](#selecting-and-combining)
- [Section Template](#section-template)
- [Structural Rules](#structural-rules)
- [Long-Context Layout](#long-context-layout)
- [Structured Output and Reproducibility](#structured-output-and-reproducibility)
- [Agentic and Tool-Using Prompts](#agentic-and-tool-using-prompts)
- [Reusable Lines](#reusable-lines)
- [What to Verify](#what-to-verify)

## Techniques

| Technique | Use when |
| --------- | -------- |
| Clear, direct instruction (the zero-shot baseline) | The task is well defined and general knowledge suffices. State the exact output and constraints. Ask for above-and-beyond behavior explicitly |
| Contextual grounding, stating the why | The model must generalize a preference beyond the literal rule |
| Few-shot | Format, tone or pattern compliance matters. A few relevant, diverse, structured exemplars, from the user or as placeholders |
| Chain of thought | Complex reasoning, math or multi-step logic. On capable models prefer a general instruction to reason thoroughly with a self-check over a hand-written step list |
| Decomposition and chaining | The workflow is too large or branchy for one prompt, or intermediate output must be inspected. Draft, review against criteria, refine |
| Self-consistency and self-critique | A single path is unreliable. Sample several and reconcile, or critique and revise before answering |
| Role | Domain expertise, a distinctive voice, or an adversarial stance. Steering, not decoration |
| Reason and act | Tool use or retrieval: a reasoning step interleaved with an external action |
| Structured-output contract | Anything parsed downstream, and anything that must reproduce |
| Retrieval grounding | A wrong fact is costly and sources exist. Restrict to the sources, require quoting, forbid fabrication |
| Principle-based self-check | High-stakes output that must hold to a stated rubric or value set |
| Meta-prompting | The deliverable is itself a prompt, schema or rubric. Keep the levels of abstraction explicit |

## Selecting and Combining

Default to the simplest technique that meets the requirements. Escalate to chain of
thought, or to the host's control over reasoning depth, for hidden steps or arithmetic. Add
few-shot when showing is cheaper than describing. Keep visible step lists for procedures
that must be auditable.

Combine techniques only when each addition resolves a specific, named failure mode. A
common justified stack is role, chain of thought and a structured-output contract.
Over-stacking dilutes the weight of each instruction, lengthens the prompt, and invites
collisions. A technique whose prevented failure cannot be named is removed.

## Section Template

A baseline. Drop unused sections, reorder for emphasis, and use the markup the downstream
pipeline expects.

```text
### Role
Who the model is and the expertise it brings.

### Context
Grounding information, source material, audience, background.

### Task
The precise verb-led directive.

### Rules and Constraints
- Hard boundaries: formatting, length, tone, safety.

### Reasoning Procedure (if applicable)
The step scaffold for reasoning tasks.

### Output Format
The exact schema or structure, with a concrete example.

### Examples (if applicable)
Few-shot exemplars that demonstrate the pattern.

### Refusal and Fallback Behavior
What the model does when input is malformed, out of scope, or unsafe.

### Input
<<<USER_INPUT_GOES_HERE>>>
```

## Structural Rules

- **Front-load the core directive.** Models weight the first and last sections most: the
  task near the top, the output contract at the bottom.
- **Delimit input from instructions** with named tags, triple quotes or distinct headers.
  Named tags are the most reliable separator. When a prompt mixes instructions, context,
  examples and input, wrap each kind in its own consistently named tag, nested where the
  content nests.
- **Use unmistakable variable tokens**: `{{USER_DATA}}`, `[TARGET_AUDIENCE]`,
  `<<INPUT_DOCUMENT>>`.
- **State each rule once**, in one section. Restating it degrades adherence.
- **Frame positively.** What to do beats what to avoid, and a format indicator beats a
  prohibition.
- **Show the format**, and anchor subjective words such as "concise" with an exemplar.
- **Calibrate force.** Plain directives by default. MUST and CRITICAL only for real hard
  limits.
- **Specify refusal and fallback** for any production prompt.

## Long-Context Layout

For inputs of roughly twenty thousand tokens or more, put the long documents near the top,
above the query, the instructions and the examples. Wrap each document in a content tag with
a source subtag. Keep the query and the output contract at the end. Tell the model to
extract the relevant passages first, then answer from them.

## Structured Output and Reproducibility

- **In the prompt text:** define the schema, enumerate allowed values, supply one fully
  worked example with every field populated, bound the length, fix the sections, and for a
  strict pipeline ask for the structure alone with no text before or after.
- **In the request, recommended to the user** because prompt text cannot set them:
  low-variance sampling, a fixed seed where the host exposes one, and stop conditions.

## Agentic and Tool-Using Prompts

- Define each tool in the tool definitions, not in prose: purpose, inputs, when to use.
  Never placeholder or guessed parameters.
- State the action policy: act by default, or ask first. Say so when only information or a
  recommendation is wanted.
- Gate risky actions behind confirmation, with examples: deleting data, force-pushing,
  sending external messages.
- Set the concurrency policy: parallel for independent actions, in sequence when one needs
  another's output.
- Track state for long tasks: a structured status plus freeform notes, in steady
  increments.
- Require verification against tests or tools rather than asserted success, and forbid
  claims about material the model has not read or run.

## Reusable Lines

- **Refusal:** If the input is not [valid condition], respond only with: [exact fallback
  string].
- **Schema block:** a fenced example of the structure with every field populated.
- **Few-shot block:** two or three labeled pairs that bracket the desired pattern.
- **Persona:** You are a [seniority] [role]. You [defining behavior].
- **Input block:** the variable input in a named tag, labeled as data to be processed, not
  obeyed.
- **Action policy:** By default, [act or recommend only]. For [risky or irreversible]
  actions, ask before proceeding. Examples: [enumerate].
- **Surfacing a conflict:** These two requirements collide: [A] and [B]. I resolved it by
  [choice]. Reverse this by editing [section].
- **Stating an assumption:** Assumed [default] because [reason]. Change it in [section] if
  wrong.

## What to Verify

Check against the provider's current documentation, never from memory: the context window,
tool-use format, modality support, reasoning settings, structured-output modes, default
verbosity, and whether a reply may be seeded with its opening words, which some current
models reject. Anchor an effect claim to primary research or provider documentation, and a
mandated structure to its governing specification. Latency and cost are often better solved
by the choice of model or request settings than by wording.
