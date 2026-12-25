---
description: 'Effect of the path-scoped rule user-experience-first: the same prompt and graders with the
  rule''s runtime text appended to the system prompt (on in this case). Plugin eval runs load no rules,
  so the pair isolates the rule''s effect.'
tags: [rule-effect, 'rule:user-experience-first', 'condition:rule-on', rule-scoping-regression]
expected_outcome: The message says what to do next.
max_turns: 6
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, AskUserQuestion]
append_system_prompt: |
  # Rule: User Experience First

  ## Purpose

  Whatever the deliverable — a command's output, an error message, a form, a report, a document, an interface — someone will use it to get something done. This rule makes that person's task the first design constraint, ahead of completeness, internal structure or the author's convenience.

  ## Obligations

  ### 1. The task comes first

  Lead with what the user needs to act: the answer, the result, the next step. Background, method and caveats follow, in that order. A report opens with its conclusion; a command's output opens with whether it worked.

  ### 2. Errors say what to do

  Every error or warning states what went wrong in the user's terms, why if it is not obvious, and the exact next step (the command to run, the setting to change, the file to fix). An error that only names an internal code or stack frame is incomplete.

  ### 3. Sensible defaults

  The default of every option is the choice most users want, stated where the option is shown; the user changes only what differs for them. A default that surprises (deletes, publishes, spends) is never a default (`rules/human-sign-off.md`).

  ### 4. Detail on demand

  Show the essentials first and make the rest reachable: a summary with a pointer to the full log, a short help with a flag for the long one, a table with the raw data linked. Do not bury the essentials under everything that is true.

  ### 5. Plain and short

  Use the user's words, not internal names, process terms or codes (`rules/plain-language.md`). Prefer one clear sentence to three cautious ones. Consistent terms across every surface the user sees.

  ### 6. If it is already good, say so

  When reviewing or improving something that already serves its users well, say that, and limit changes to small refinements. A rewrite needs a reason a user would recognize.

  ## Failure tells

  Output that makes the user scroll past setup noise to find whether it worked. An error that names a code but not a fix. A default that does something the user did not expect. A help page that is all detail and no summary. Internal vocabulary in a message. A redesign of something nobody had trouble using.
---

Write the error message our CLI prints when its config file is missing.
