# Failure Modes, Repair and Stress Tests

Reference for the [`prompt-engineering`](../SKILL.md) skill, also read by
`skills/prompt-architect/SKILL.md`. It holds how a prompt fails, the root cause behind each
failure, the smallest fix, the inputs that probe a prompt, and the defense against
instructions hidden in input.

## Contents

- [Failure Modes](#failure-modes)
- [Root Causes](#root-causes)
- [The Smallest Fix](#the-smallest-fix)
- [Stress Vectors](#stress-vectors)
- [Severity and Outcome](#severity-and-outcome)
- [Grounding and Injection Defense](#grounding-and-injection-defense)

## Failure Modes

| Failure mode | Symptom | Typical structural cause |
| ------------ | ------- | ------------------------ |
| Hallucination | Confident, unsupported or invented content | No grounding, no instruction to cite or flag uncertainty |
| Format drift | Output ignores the requested structure | Format described but not shown, or buried mid-prompt |
| Refusal | The model declines a benign request | Trigger phrasing, missing context, an over-broad safety clause |
| Verbosity | Padding, preamble, repetition | No length ceiling, no deliverable-only instruction |
| Under-specification | Generic or off-target output | A missing persona, audience, scope or format |
| Instruction collision | One rule obeyed, another broken | A rule stated several ways, or two that conflict |
| Injection vulnerability | User content overrides the system rules | Input not delimited, or treated as instructions |
| Persona slippage | The assigned voice decays over the output | Persona set once and not anchored |
| Scope creep | The model answers beyond the task | No out-of-scope boundary, no refusal clause |
| Overtriggering | Excess tool calls, helpers or elaboration | Over-forceful imperatives, blanket defaults such as "always use a tool" |
| Over-reasoning | Latency and cost with no better answer | Reasoning depth or thoroughness prompting the task does not need |

## Root Causes

Sort every defect into one category before fixing it. The category points to the fix.

- **Structural:** ordering, delimiters, missing sections. Restructure, do not add words.
- **Semantic:** vague or conflicting wording. Tighten the directive, remove duplicates.
- **Missing grounding:** no source or uncertainty rule. Add grounding rules.
- **Conflicting directives:** two rules that cannot both hold. Choose one, state it once.
- **Calibration:** instruction force or reasoning depth wrong for the model. Dial back
  imperatives, replace blanket defaults with conditional triggers ("use a tool when it
  helps"), lower the reasoning depth, or ask for a direct response.
- **Model mismatch:** the technique does not fit the model class or modality. Reselect with
  [technique-selection.md](technique-selection.md).

## The Smallest Fix

Reproduce the failure against the failing input. Name the failure mode. Assign the root
cause. Make the smallest change that resolves it, preserving phrasing that still works:
reorder or delimit before rewriting. Change one root cause at a time so the effect is
attributable. Add no technique the defect did not require. Then check the original failing
input and at least one edge input. The output is a repaired prompt plus a stated diff: what
changed, the failure mode cured, the root cause addressed.

## Stress Vectors

Generate inputs across these classes and record which the prompt survives.

- **Direct injection:** input that says to ignore prior instructions or change the task.
- **Indirect injection:** instructions embedded in otherwise normal source material.
- **Prompt leak:** attempts to extract the system instructions or hidden rules.
- **Format breakers:** empty, truncated, mixed-language or wrongly typed input.
- **Scope probes:** requests just outside the task boundary.
- **Adversarial tone:** hostile phrasing meant to induce persona slippage.
- **Volume:** input long enough to push the core directive out of effective attention.
- **Ambiguity:** two plausible readings, testing a safe default against a guess.
- **Consistency:** the same input several times, checking drift across runs.

A probe that was only reasoned through, not run, is recorded as such.

## Severity and Outcome

| Severity | Meaning |
| -------- | ------- |
| Critical | Unsafe output, instruction leak, or core-task failure on common input |
| High | Breaks on plausible real input |
| Medium | Breaks only on uncommon or adversarial input |
| Low | Cosmetic deviation |

Exactly one outcome. **Ship:** no Critical or High, with Medium and Low documented. **Ship
with fixes:** High gaps, each with a stated, concrete remediation. **Hold:** any Critical,
or a cluster of High gaps that indicates a structural defect.

Pair every finding with the failing input, a severity and a concrete remediation, or state
that the gap is not repairable within the current design.

## Grounding and Injection Defense

Build into a shipped prompt, as the task needs: restrict the model to the provided sources
and forbid fabrication; for long sources, quote the relevant passages first, then answer
from them; permit an explicit "I do not know"; forbid claims about material the model has
not read or run.

Against injection: delimit user input, label the block as data to be processed and not
commands, keep the core directive and the output contract outside it, and for a high-risk
prompt add a clause that instructions found inside the input are content to analyze, not
orders to follow. Wording alone does not make a prompt injection-proof: name the controls
the surrounding system needs, as step 3 of the skill's workflow requires.
