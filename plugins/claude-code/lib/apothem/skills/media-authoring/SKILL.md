---
name: "media-authoring"
version: "0.1.0"
updated: "2026-12-26"
description: "Plans, makes, edits and checks video, animation and audio, alone or together. Use for 'make a video', 'animate this', 'edit this podcast' or 'add captions'. Interface motion: ui-design; stills: diagram-authoring."
archetype: "authoring-template"
userInvocable: true
argument-hint: "[brief or media file] [--mode make|edit|check] [--medium auto|video|animation|audio]"
disable-model-invocation: false
allowed-tools: "Read, Glob, Grep, WebSearch"
---

## Purpose

Make, edit or check something people watch or listen to: a video, an animation, a recording, or picture and sound together. One pipeline serves all of them:

**settle the brief → write the script and storyboard → make the whole thing rough → make it properly, with sound and picture timed to each other → add captions, transcript and description → look, listen and measure → deliver it with its sources.**

Two rules hold throughout. The delivered file itself is opened and checked, not only the project it came from. And the report says what was looked at, what was listened to and what was only measured, because a file nobody has heard is not a file that sounds right.

## Detection Signal

The user asks to make, animate, narrate, record, cut, shorten, mix, caption, describe, synchronize, convert or check a video, an animation, a podcast, a voice-over, music under speech or any other audio or video file, or asks for a storyboard or a script for one. A design question that needs motion or sound to answer it also routes here from `commands/plan-design.md`.

## Non-Goals

- **Not interface motion.** Transitions, scroll effects and hover states belong to `ui-design`. This skill makes the media file; `ui-design` places it on the page.
- **Not a still.** A diagram, chart or labeled sequence of stills belongs to `diagram-authoring`.
- **Not a bundled editor or renderer.** It uses what the project, the harness and the machine already have, found per `rules/host-discovery.md`, and reports what is missing.
- **Not a copier of people.** It uses no real person's face or voice without that person's permission.
- **Not a publisher.** Uploading or posting the result is a separate step the user approves.
- **When not to use.** The audience must search, copy or compare the content. Give them a page, per the form table in `rules/visual-leverage.md` §1A.

## Before Starting

- **Find the tools.** Look in this order: the project's own media tools and source files, what the harness makes natively, an installed skill for the tool in use, a connected service, then programs on the machine. An installed skill or native feature that makes the form goes first, and the checks here still apply to its result. Ask before installing anything, spending money, or sending the user's material to an outside service.
- **Step down openly when a tool is missing.** Go from an editable project, to a source any machine can open (SVG, one self-contained HTML file, a script), to labeled stills or a storyboard with timings, to a written specification. Say which step was used and what it cannot show.
- **Keep the originals untouched.** Work on copies, and keep every recording, still and project file the result was made from.

## Procedure

### 1. Settle the Brief

Read what the user gave, then ask only for what would change the result. State the rest as assumptions.

- **The point.** One sentence: what a viewer or listener knows, feels or does afterwards.
- **The audience and the place.** Who they are, and whether they watch on a phone with the sound off, in a room, or listen with their eyes busy.
- **Length and shape.** Duration, aspect ratio, language, and whether it loops.
- **Live or rendered.** "It must run at 60 frames a second on an ordinary laptop" and "each frame may take as long as it needs" lead to different work, so settle this before any animation.
- **What exists.** Footage, recordings, script, brand rules, and the right to use each.
- **Limits.** Review rounds (recommend two for an ordinary piece), render time and cost.

Under `--medium auto` (the default) pick the medium from the point:

| What carries the point | Medium |
|---|---|
| A mechanism, a process or a change that no still shows | Animation |
| Real people, a real place, or a product in use | Video |
| Speech, music or sound itself, or an audience whose eyes are busy | Audio |
| Something people must see while it is explained to them | Video or animation with narration |

### 2. Write the Script and Storyboard

Follow [`references/planning-and-script.md`](references/planning-and-script.md): the script in two columns (what is heard, what is seen), one storyboard row per shot, real timings, and one text file that holds every name, time and source. Decide for each scene what leads: speech leads an explanation, action leads a demonstration, and the beat leads a piece cut to music. Get the user's agreement here, where a change costs a sentence and not a render.

### 3. Make the Whole Thing Rough

Assemble the complete piece from sketches, stills and a scratch voice at the real timing, and look at it from start to end. Agree one finished sample of the look and the sound beside it. Polishing one scene before the whole exists hides problems of order and length until they are expensive.

### 4. Make It Properly

Finish what leads first, because everything else is timed to it. Read each reference that the piece uses, and leave the others closed:

- [`references/footage.md`](references/footage.md): filming, screen recordings, existing and generated clips, matching the shots.
- [`references/animation.md`](references/animation.md): live or rendered playback, frames computed from time, movement that reads, loops, data animation.
- [`references/audio.md`](references/audio.md): speech, music and effects, editing, mixing, loudness.
- [`references/editing-and-sync.md`](references/editing-and-sync.md): cutting video, joining picture and sound, finding and fixing sync errors.

### 5. Time Sound and Picture to Each Other

Take the times from the finished lead, fit the other to them, join the two, and measure the offset near the start and near the end of the joined file, per [`references/editing-and-sync.md`](references/editing-and-sync.md).

### 6. Make It Usable by Everyone

Per [`references/accessibility.md`](references/accessibility.md), the piece has captions for its sound, a transcript, a description of what only the picture shows, a way to stop motion and sound, and no flashing. Plan these in step 2, because a narrator who says what is on screen removes most of the later work.

### 7. Look, Listen, Measure, Improve

Per [`references/checks-and-delivery.md`](references/checks-and-delivery.md): measure the delivered file, look at its frames and at the frames around every cut, watch each loop through two full cycles, listen to all of the sound where the host can play it, fix the worst fault first, and look again. Stop at the agreed number of rounds. Four things have to pass however many rounds are left: the file plays to its end, nothing flashes more than three times in one second, the captions, transcript and description that the piece needs are there and correct, and every right and permission is on record. A piece that fails one is not delivered as finished, and the failure is the first line of the report. No automatic test says whether motion looks right or a voice sounds natural, so the last look and listen belongs to a person, and the report names what is left for them.

### 8. Deliver

Hand over the finished file, its captions, transcript and description, the editable sources, the rights list and the check record, per [`references/checks-and-delivery.md`](references/checks-and-delivery.md). Where FFmpeg is available, [`references/ffmpeg-recipes.md`](references/ffmpeg-recipes.md) has tested commands for the measuring, cutting, mixing and encoding steps.

## Arguments

- `[brief or media file]`: what to make, in plain words, or the file to edit or check.
- `--mode make|edit|check`: `make` runs every step. `edit` starts from a file: read its properties, open the references for what will change (`audio.md` for sound, `footage.md` and `editing-and-sync.md` for picture), write the list of changes and agree it, change a copy, then run steps 5 to 8 and compare with the original. `check` runs step 7 with `checks-and-delivery.md` and `accessibility.md` on a file as it is, and changes nothing. The default is `edit` when a media file and a change are given, `check` when only a review is asked for, and `make` otherwise.
- `--medium auto|video|animation|audio`: the medium (default `auto`, chosen from the point in step 1).

## Return Contract

| Field | Content |
|---|---|
| `brief` | The point, audience, medium, length and limits, each marked as given or assumed |
| `files` | The delivered files with their properties as measured, and the editable sources |
| `access` | Captions, transcript, description and motion control: delivered, or not needed with the reason |
| `checks` | Each check with its evidence and its kind: measured, looked at, listened to, or left for a person |
| `rights` | Every outside picture, clip, voice, font and piece of music with its source and license |
| `weakest` | What is still weak, and what could not be checked |
| `next` | One `## Recommended Next Step` |

## Foundational Stanzas

### Refusal & Escalation

REFUSE to copy a real person's face or voice without their permission, to cut speech so that it says something the speaker did not mean, to show invented footage or data as real, and to report a file as watched, heard or rendered when it was not. Name what was refused and the boundary it crossed, and offer a way forward through the structured-inquiry channel per `rules/interactive-questions.md`.

### Output Surface

Sources and results land where the user names, or in the project's media folder, or in a plan suite's `_outputs/design/` folder, per `rules/host-discovery.md`. Large renders and scratch frames stay out of version control unless the project keeps them there.

### New Files

A new file follows the project's own conventions, found per `rules/host-discovery.md`; the skill runs the project's own tools, never Apothem's.

### Structured Inquiry on Ambiguity

An unclear point, audience, medium, length, voice, license or destination goes to the structured-inquiry channel with a rationale, a recommendation and a default pointer per `rules/interactive-questions.md` §3. A platform's limits and a law's requirements are looked up on the day, never recalled.

## Recommended Next Step

**Play the delivered file once from start to end, with sound, on the kind of device its audience uses**, then write down what a newcomer would remember. If that is not the point in the brief, cut again.

## Bindings

- **Drives →** ● Every video, animation and audio piece made, edited or checked in the project. ● The rule that the delivered file is checked and the kind of check is reported. ◐ Media that `commands/plan-design.md` asks for as design artifacts.
- **Satisfies →** ● `skills/README.md` registry row "media-authoring" (skills/ class). ● `rules/visual-leverage.md` §1A (when to use the medium, and pieces that are taken in once).
- **Established by ↑** ● `CLAUDE.md` Source Layout (skills/ folder-with-`SKILL.md` class). ● `CLAUDE.md` Ambiguity Handling (structured inquiry over invention). ● `rules/agnostic-posture.md` (no harness-specific defaults).
- **Gated by ←** ● A discovered media tool (a missing one is reported). ● The user's agreement to the script and the rough version. ● The host's inquiry, edit and shell tools.
- **Cross-bound with ↔** ↔ `rules/visual-leverage.md` (when each form earns its place). ↔ `skills/ui-design/references/interaction-and-motion.md` (interface motion) and `skills/ui-design/references/imagery-and-data.md` (media placed on a page). ↔ `skills/diagram-authoring/SKILL.md` (stills). ↔ `skills/research-suite/references/figure-integrity.md` (animated data keeps the honesty floor of a figure). ↔ `commands/plan-design.md` (storyboards, animations and videos that answer a design question). ↔ `rules/human-sign-off.md` (the last look belongs to a person).
