# Optimization Problem Classes

Reference for the [`optimize`](../SKILL.md) skill, step 2. Classify the model by its structure, not by its subject: a staff rota and a factory schedule can share a class, and two budget questions can fall into different ones.

## Contents

- [How to classify](#how-to-classify)
- [Class table](#class-table)
- [Everyday examples](#everyday-examples)
- [Routing variants](#routing-variants)
- [Pitfalls that change the class](#pitfalls-that-change-the-class)

## How to classify

Answer these in order. The first answer that narrows the class decides the row in the table below.

1. **Are any variables whole numbers, yes/no choices, orderings, or assignments?** Yes means an integer or combinatorial class.
2. **Are the objective and every constraint straight-line (linear) in the variables?** Yes means a linear class.
3. **Are there squared terms or products of variables?** In the objective only, with a bowl shape, means quadratic. In the constraints, it means a conic or nonlinear class.
4. **Is the model convex?** A convex model has one best region and local search finds it; a nonconvex one can trap a method in a local optimum.
5. **Can the objective be written down at all?** When it comes only from running a simulation, a lab test, or another program, the problem is black-box.
6. **How long does one evaluation take?** Seconds or more per evaluation makes the evaluation budget the main constraint.
7. **Is there more than one objective that cannot be traded at a fixed rate?** Then the answer is a trade-off curve, not one point.
8. **Are some data uncertain in a way that matters?** Then the model needs scenarios, a safety margin, or a chance constraint.

## Class table

| Class | Recognition cue | Standard form | Typical size handled exactly |
|-------|-----------------|---------------|------------------------------|
| Linear (LP) | Continuous variables; linear objective and constraints | minimize c·x subject to A x ≤ b, x ≥ 0 | Very large; millions of variables are routine |
| Quadratic (QP) | Linear constraints; convex quadratic objective | minimize ½ xᵀQx + c·x subject to A x ≤ b | Large when Q is sparse |
| Conic | Norms, square roots, or quadratic terms inside constraints, still convex | Linear objective over a cone | Medium to large |
| Mixed-integer (MIP) | Some variables integer or yes/no; otherwise linear (or quadratic) | LP or QP with integrality | Varies widely; strong formulations matter more than size |
| Routing | Visit stops in an order with capacities or time windows | Assignment plus ordering | Small to medium exactly; large by heuristics |
| Scheduling | Assign tasks to time slots and resources with precedence and capacity | Assignment with time-indexed or sequencing variables | Small to medium exactly; large by heuristics |
| Packing and cutting | Fit items into bins or cut pieces from stock | Assignment with capacity | Medium exactly; large by heuristics or column generation |
| Nonlinear smooth | Curved objective or constraints with usable derivatives | minimize f(x) subject to g(x) ≤ 0 | Large when convex; local answers only when not |
| Black-box | Objective comes from a run, not a formula | Evaluate f(x) at chosen points | Bounded by the evaluation budget |
| Multi-objective | Several goals with no agreed exchange rate | Pareto set of non-dominated answers | Depends on the single-objective class |
| Under uncertainty | Data known only as ranges or scenarios | Scenario, robust, or chance-constrained model | Grows with the number of scenarios |

## Everyday examples

| Decision | Variables | Objective | Constraints | Class |
|----------|-----------|-----------|-------------|-------|
| Weekly staff rota | Who works which shift (yes/no) | Fewest unmet preferences | Every shift covered, rest hours, contract hours | MIP or scheduling |
| Delivery routes | Order of stops per vehicle | Shortest total distance or time | Vehicle capacity, delivery windows | Routing |
| Budget split across projects | Amount per project | Highest expected benefit | Total budget, minimum per project | LP, or MIP with yes/no funding |
| Meal plan | Servings of each food | Lowest cost | Nutrient minimums and maximums | LP |
| Production mix | Units of each product | Highest profit | Machine hours, materials | LP, or MIP with batch sizes |
| Cutting stock | Pattern counts per stock length | Least waste | Demand per piece length | MIP |
| Exam timetable | Slot and room per exam | Fewest student clashes | Room capacity, invigilators | Scheduling |
| Simulation tuning | Model parameters | Smallest error against measurements | Parameter ranges | Black-box |

## Routing variants

A routing request is classified one step further, because each variant changes the model and the methods that work. Name every variant that applies; real requests often combine several.

| Variant | Recognition cue | Everyday example | What it adds to the model |
|---------|-----------------|------------------|---------------------------|
| Single tour | One vehicle or person visits every stop once and returns | One errand run through town | Visit order only; small cases solve exactly |
| Capacity | Vehicles carry a limited load | Grocery deliveries in vans | A load limit per route |
| Time windows | Stops accept visits only at set times | Home repairs booked in slots | Arrival times and waiting; hard or soft windows |
| Pickup and delivery | Each load is collected at one stop and dropped at another | Moving items between branches, ride sharing | Pairing and order constraints between stops |
| Several depots | Vehicles start from different bases | Technicians starting from home | Depot assignment per vehicle |
| Mixed fleet | Vehicles differ in capacity, cost or what they may carry | A car and a van | Per-vehicle limits and costs |
| Optional stops | Not every stop must be visited; each has a value | A salesperson's day with more leads than hours | A choice per stop and a value to collect |
| Split delivery | One stop may be served by more than one vehicle | Bulk orders larger than one van | Delivered amount per vehicle and stop |
| Several days | Visits repeat on a pattern over a horizon | Weekly care visits | A day assignment per visit |
| Open routes | Vehicles do not return to the start | Contract drivers ending at home | No return leg |
| Street coverage | Streets, not points, must be covered | Snow ploughing, meter reading | Arcs to traverse instead of nodes to visit |
| Driver rules | Shift length, breaks, legal driving time | Any paid driver | Duration limits and break placement |
| Changing data | Orders, travel times or demands change during the day | Same-day delivery | Re-solving with a warm start, or scenarios for uncertain times |

Exact methods handle the single tour into the thousands of stops and the richer variants only for small cases; beyond that, large neighbourhood search and other metaheuristics are the usual choice, with a lower bound reported when one is cheap (see [`method-selection.md`](method-selection.md)).

## Pitfalls that change the class

- **A yes/no hidden in a cost.** A fixed charge for using a machine at all turns an LP into a MIP.
- **Products of variables.** Price times quantity, both chosen, is nonlinear. It has an exact linear rewrite when one factor is a yes/no choice (or takes few values) and the other is bounded; otherwise a linear form is only an approximation.
- **Absolute values and maxima.** Minimizing one, or bounding it from above, stays linear after a standard rewrite with an extra variable. Maximizing one, or bounding it from below, needs a yes/no variable and turns an LP into a MIP. Record the rewrite.
- **Big constants.** A "big-M" constant that is far larger than needed weakens a MIP and slows it; derive the smallest valid value from the data.
- **Symmetry.** Interchangeable vehicles or staff make the search repeat itself; add an ordering rule that breaks the symmetry.
- **Units.** Mixing hours and minutes, or totals and rates, produces a model that solves and means nothing. Check every term.
