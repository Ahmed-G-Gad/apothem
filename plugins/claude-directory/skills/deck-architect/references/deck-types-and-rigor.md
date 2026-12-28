# Deck Types and Rigor

Reference for the [`deck-architect`](../SKILL.md) skill. It holds the spine and must-have
slides of each deck type, the severity scale and audits of a review, sourcing, rights and
credits, and the locale, brand and accessibility standards.

## Contents

- [Deck-Type Playbooks](#deck-type-playbooks)
- [Titles and Headlines](#titles-and-headlines)
- [Severity Scale](#severity-scale)
- [Narrative-Chain Audit](#narrative-chain-audit)
- [Distortion Taxonomy](#distortion-taxonomy)
- [Evidence and Charts](#evidence-and-charts)
- [Sourcing and Pacing](#sourcing-and-pacing)
- [Rights, Confidentiality, Disclosure](#rights-confidentiality-disclosure)
- [Credits, Presenters, Approval](#credits-presenters-approval)
- [Locale and Brand](#locale-and-brand)
- [Accessibility Floor](#accessibility-floor)
- [Choosing a Platform](#choosing-a-platform)
- [Item Templates](#item-templates)
- [Phrasing](#phrasing)
- [What to Verify](#what-to-verify)

## Deck-Type Playbooks

Surface an omitted must-have slide. The venue's guidelines override.

| Deck type | Spine | Must carry |
| --------- | ----- | ---------- |
| Investor pitch | Problem, solution, why now, proof | Problem, solution, market size with a stated base, product, traction, business model, competition, team, ask |
| Board or executive update | Situation, complication, resolution, answer first | Headline summary, the decision needed, metrics against target, risks, ask |
| Conference talk | Hook, tension, evidence, takeaway | Title, one takeaway, problem, method, result, implication |
| Keynote | A deliberate arc to one memorable idea | Hook, throughline, a few movements, closing idea |
| Academic defense | Question, method, results, contribution | Question, gap, method, results, contribution, limitations, future work |
| Sales | Problem, solution, benefit, proof | The customer's problem, solution, differentiated benefit, proof, pricing or next step |
| Training | What, why, how, practice | Objectives, the concept, an example, a check for understanding, summary |
| Internal proposal | Situation, options, recommendation | Options with trade-offs, cost and plan, ask |

## Titles and Headlines

Content headlines are full-sentence takeaways, so the headlines alone carry the argument.
The deck title is specific and message-bearing within the venue's cap. The agenda mirrors
the spine. The abstract states problem, contribution and takeaway within the cap.

## Severity Scale

| Level | Meaning | Examples |
| ----- | ------- | -------- |
| S1 Fatal | The deck cannot achieve its objective as built | The message is absent or contradicted by its own evidence, a pitch has no ask, a central number is fabricated or unsourced |
| S2 Major | A key section undermines persuasion, fixable by restructure, a corrected chart or a scoped-down claim | A buried climax, a truncated axis under the load-bearing trend, an overrun that kills the ask |
| S3 Minor | Weakens clarity or impact, not the core case | An overloaded slide, a label headline, a missing source on a non-central figure |
| S4 Editorial | Presentation and compliance | A typo, an off-brand color, missing decorative alt text |

Every finding carries its location, quoted or referenced evidence, a severity, and a
counter-move executable with material on hand, or the statement that it is not repairable
without new material. Calibrate to evidence: invent no flaws, soften none.

## Narrative-Chain Audit

Walk in order, since a break caps everything downstream: **audience** (the room and its
decision power); **objective** (one decision or action); **core message** (one sentence every
slide serves); **setup** (stakes the audience cares about); **tension** (a real gap, not a
status report); **evidence** (accepted and sourced proof); **resolution** (relieves the
tension that was set up); **ask** (specific and unambiguous).

## Distortion Taxonomy

Name the mechanism: truncated axis, dual-axis deception, cherry-picked baseline, missing
denominator, survivorship, unattributed testimonial, vanity metric, false dichotomy, buried
assumption, precision theater.

## Evidence and Charts

- Every external number, quote, image and chart is sourced on the slide or in the appendix.
  Unsourced is not deliverable.
- Value axes start at true zero or disclose the baseline. Never a dual axis to manufacture
  correlation.
- Every rate, percentage and multiple states its base and sample size, and a number sits
  next to a comparison the audience can judge. Uncertainty appears where the claim needs it.
- Palettes are colorblind-safe with direct labels, and a second channel besides color
  carries any meaning.
- An implausibly clean metric, an unqualified multiple, a hockey stick off a tiny base, or a
  guaranteed outcome demands the base, the source, the time window and the disclosure first.
- A key-number slide carries magnitude, comparison, base and source together.

## Sourcing and Pacing

Establish the source, date and definition of each external fact, number, quote, image, logo
and chart, record it in the source registry, and state where it appears. A decision-critical
absence is a question to the user, never an assumption. Flag slides, charts or text reused
from any earlier deck, the team's own included, and recommend attribution, a fresh source
line or a redraw.

Plan roughly one to two minutes per content slide, confirmed against the venue. The close
drives the ask and stops, with nothing after the ask in the timed flow.

## Rights, Confidentiality, Disclosure

Every photo, logo, icon, screenshot and font needs a cleared right for the delivery and its
distribution. Customer logos and named customers need permission. Fonts need embedding rights
for the export format. Mark confidentiality where content requires it, carry the
forward-looking-statement disclaimer the context requires, disclose conflicts of interest,
and confirm consent and the data-protection regime wherever real people appear. None of this
is legal advice. Never fabricate a permission, license, disclaimer or status.

## Credits, Presenters, Approval

A content credit requires genuine contribution: shaping the message or analysis, producing
content or visuals, or owning the data behind a claim. Presenting is a role, not a credit.
Funding, sponsorship or seniority alone earns neither; courtesy goes to a thanks slide.
Roles: message and strategy, content and writing, data and analysis, visual design, charting,
editing and review, presenter, subject-matter source, approval and sign-off, coordination.

## Locale and Brand

Detect the English locale from spelling, dates and decimals, lock it, and honor it: US
spelling with month-day-year dates; UK and AU spelling with day-month-year; CA spelling.
Format currency, numbers and dates to the audience's convention, name the currency when more
than one is plausible, and set right-to-left direction where the language requires it.

A corporate guideline maps its palette, fonts and logo rules onto the token roles. An
official template is preserved intact. A reference deck yields an inferred palette, scale and
pattern, mapped into the tokens. The brand owner is the final authority.

## Accessibility Floor

WCAG 2.2 level AA: contrast of at least 4.5:1 for normal text, and 3:1 for large text (about
24 pixels, or 18.7 bold) and meaningful graphics. Never color alone. Body type at or above
the projected floor. Alt text on meaningful images, empty alt on decorative ones, a reading
order a screen reader can follow. Captions on embedded media, and a transcript or script for
a presented or recorded talk. No uncontrollable auto-advance or gratuitous motion. Confirm
the legal regime that applies and adapt.

## Choosing a Platform

The Markdown build suits version control and exports to PDF, editable files and HTML. Editable
platforms serve mandated templates, live co-editing, or recipients who must edit. Web decks
serve interactive or self-running talks. PDF serves fixed leave-behinds. The venue's rules
are final; read them at its official source for the current cycle.

## Item Templates

- **Storyboard row:** position, assertion, evidence or visual, layout.
- **Red-team item:** severity and location, evidence, counter-move.
- **Feedback triple:** the reviewer verbatim, the response, the exact change or a reasoned
  no-change.
- **Question item:** the question, the spoken answer, the one fact with its source, the
  backup slide.
- **Script row:** identifier and headline, time target, spoken line, transition.
- **One-pager:** objective, core message, three supports, the ask, key sources.

## Phrasing

Concede with "We agree, and we have revised accordingly," plus the exact change. Defend with
"We respectfully retain the original," naming the evidence and what it shows. Decline with "I
cannot confirm this," plus what would confirm it. Banned unless the brand genuinely uses
them: synergy, leverage as a verb, circle back, best-in-class, world-class, move the needle,
low-hanging fruit, paradigm shift, at the end of the day, game-changer, and disrupt as a
vanity verb. Coin no jargon the audience does not already use.

## What to Verify

The live source outranks this file. Quote it with the date read; when that is not possible,
say "I cannot confirm this" and name the body to ask. The W3C holds WCAG, ISO the 40500
designation, ETSI and EUR-Lex the European standard EN 301 549 and the European Accessibility
Act, the US Access Board Section 508, each vendor its own platform, the brand owner the brand
rules, and the venue its current guidelines. As of December 2026: WCAG 2.2 is the current
Recommendation and ISO/IEC 40500:2025 matches it. ETSI published EN 301 549 V4.1.1, aligned
with WCAG 2.2, in September 2026, while V3.2.1, on WCAG 2.1, is the version to rely on in the
EU until the new one is cited in the Official Journal. Section 508 incorporates WCAG 2.0 AA.
