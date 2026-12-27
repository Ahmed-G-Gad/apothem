# Agent Team Design

Reference for the [`prompt-engineering`](../SKILL.md) skill. It designs a small team of agents for one recurring workflow of the user's: who does what, how work moves between them, the prompt of each, and how to tell that the team works. It is a design on paper. Building and running it follows the project's own tools, and how the assistant hands out its own work is a different matter, held in `rules/agent-orchestration.md`.

## Contents

- [Choose one workflow](#choose-one-workflow)
- [Blueprint](#blueprint)
- [Flow and hand-overs](#flow-and-hand-overs)
- [Prompts and the task template](#prompts-and-the-task-template)
- [Tools](#tools)
- [Tests and measures](#tests-and-measures)
- [First week](#first-week)
- [What to deliver](#what-to-deliver)
- [Example: a research team](#example-a-research-team)

## Choose one workflow

Pick one workflow that has clear inputs, steps that repeat, an output whose quality can be measured, and a result somebody needs. A broad wish ("automate our marketing") is narrowed to one such workflow, and what was set aside is named.

Then ask whether one agent with one good prompt would do. That single agent is the control the team has to beat (see [Tests and measures](#tests-and-measures)). One useful team beats a cast of roles copied from a company's departments.

State every assumption about the workflow, its volume, and its users before designing on top of it.

## Blueprint

One row per agent:

| Column | Holds |
|---|---|
| Owns | The one result it is answerable for |
| Starts when | The event or hand-over that triggers it |
| Receives | Each input, and where it comes from |
| May use | The tools and permissions it needs, and no others |
| Hands on | The output, its form, and who gets it |
| A person checks | What is reviewed before the work goes on, or `nothing` with the reason |

An agent earns its row by needing something the others lack: other tools or permissions, a context kept apart, or a judgment that must be independent of the work it judges. A row that has none of these is merged into its neighbor.

Beside the table, list **what not to build yet**: each agent, tool, or connection that was considered and left out, and what would have to happen for it to be worth adding.

## Flow and hand-overs

Follow one piece of work from its trigger to the delivered result and write down:

- **Order.** An agent waits for another only when it needs that one's output or uses the same thing (a file, a database, an account). The rest run side by side.
- **The hand-over package.** The goal, the item itself by path and version, the criteria it must meet, its known limits, and what the receiver is asked to do. The receiver should not need the sender's conversation.
- **Checks.** What a program can check (a schema, a total, a link that opens) runs as code between agents. An agent judges only what a program cannot, and never its own work.
- **Questions.** Which agent may ask the user, about what, and what it does while it waits.
- **Failure.** Who gets a rejected item back, with the reason, the evidence, and what must stay as it is; how many tries it has; and what happens when they run out or an agent never answers.
- **Coming together.** Which parts must all arrive before the result is assembled, which may be missing, and who checks the whole after assembly.
- **People.** A person approves the step that is hardest to undo (`rules/human-sign-off.md`), not the step an agent is least sure of.
- **Learning.** Where corrections are recorded, and who decides that one changes a prompt.

Draw the flow as a diagram once it has more than three agents or any loop (`skills/diagram-authoring/SKILL.md`).

## Prompts and the task template

Write each agent's prompt with the workflow in [`SKILL.md`](../SKILL.md), with its own eval cases. A prompt for a team member holds, besides the role, the instructions, and the output schema:

- what it is responsible for, and the neighboring work that is not its job;
- the decision rules for the choices it meets often;
- when to use each tool, and when not to;
- when to stop and pass the matter on, and to whom;
- what to do when an input is missing, a tool fails, or the evidence is thin. It says so in its output; it never fills the gap.

Add one **task template**, the form that starts every run: the goal, the inputs, the limits, what done looks like, and who receives the result.

## Tools

Name the smallest set that runs the workflow, with one line per tool on what would not work without it. Prefer what the user already has. A tool that no row of the blueprint uses is left out.

## Tests and measures

- **Cases.** At least five realistic runs of the whole workflow, taken from real past work where there is some, with one incomplete input and one that should be refused.
- **Likely failures.** The three most likely ways it goes wrong, how each would show, and which check catches it.
- **Success.** The measure, its value today, and the value that makes the team worth keeping.
- **Control.** The same cases run by one agent with one prompt. A team that does not beat it is not kept.
- **After launch.** Results accepted without a correction, the time a person spent repairing the rest, time and cost for each accepted result, all measured over whole runs, not per agent.

Keep the first round small enough to run in an afternoon.

## First week

A default, to be fitted to the user's time:

| Day | Work | Ends with |
|---|---|---|
| 1 | Do the workflow once by hand with real input | The template and the criteria, corrected |
| 2 | Build the control: one agent, one prompt | Its results on the cases |
| 3 | Build the first two agents and the hand-over between them | One item carried across |
| 4 | Add the code checks and the person's review | A bad item caught |
| 5 | Run all cases, fix the most frequent failure | The case table |
| 6 | Run on live work, a person reads every result | Corrections recorded |
| 7 | Compare with the control and with today's way | A decision: keep, change, or stop |

## What to deliver

In this order: the recommended team in a few lines and why this workflow; the assumptions; the blueprint; the flow; the prompts with their eval cases; the task template; the tools; the tests and measures; the first week; what not to build yet; the mistakes most likely with this team; what to improve after the first version. Close with the one thing to do first.

## Example: a research team

Before it starts, the lead asks for the subject, what the report is for, who reads it, and the form they want.

| Agent | Owns | Hands on |
|---|---|---|
| Lead | Scope, sub-questions, the assembled report | Assignments, then the report |
| Researcher | Sources for each sub-question, opened and dated | Claims, each with its source |
| Analyst | Patterns, conflicts, and gaps across the claims | Findings that name the claims they rest on |
| Fact-checker | Trying to refute each finding the report depends on | A verdict per finding, with evidence |
| Writer | One neutral text for the stated reader | Summary, findings, data, sources |
| Adviser | What the reader could do about it | Recommendations, marked as advice |

The researcher and the fact-checker stay separate, because a check by whoever found the claim is not independent. Analyst, writer, and adviser are the first to merge when the subject is small. For research done in the assistant itself, `/research` already runs this work and needs no design.
