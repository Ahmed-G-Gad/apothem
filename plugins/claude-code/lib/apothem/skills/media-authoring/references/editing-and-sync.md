# Editing and Synchronizing

Read at steps 4 and 5 of the [`media-authoring`](../SKILL.md) skill when existing picture or sound is cut, or when picture and sound have to meet.

## Contents

- [Before the First Cut](#before-the-first-cut)
- [Agree the Edit List](#agree-the-edit-list)
- [Cut the Picture](#cut-the-picture)
- [Decide Who Leads](#decide-who-leads)
- [How Exact Sync Has to Be](#how-exact-sync-has-to-be)
- [Find a Sync Error](#find-a-sync-error)
- [Fix a Sync Error](#fix-a-sync-error)
- [Keep the Quality](#keep-the-quality)

## Before the First Cut

Read the properties of every source: duration, frame size, frame rate, pixel shape, sample rate, channels, and the start time of each stream. Then settle one frame rate, one frame size and one sample rate for the piece, and convert the odd ones first.

Screen recordings and phone videos often have a variable frame rate. Convert them to a constant one before cutting, or picture and sound part slowly. A source whose average and nominal frame rates differ is the usual sign.

## Agree the Edit List

Write the edit as a table before touching the file, and agree it:

| Source | From | To | What happens | Why |
|---|---|---|---|---|
| `interview.mov` | 00:01:12.400 | 00:01:31.080 | keep | The answer in one sentence |
| `interview.mov` | 00:01:31.080 | 00:02:05.000 | cut | Repeats the answer |
| `screen.mp4` | 00:00:08.000 | 00:00:14.000 | over the speech | Shows the button being named |

Times are in the source's own time, so the edit can be done again from the originals. The list is delivered with the piece.

## Cut the Picture

- Cut when the viewer has seen what the shot has to show, and not before.
- Cut during a movement, or between two thoughts. Two shots of the same thing that differ only slightly look like a mistake, so change the angle or the size clearly, or cover the join with another picture.
- Keep direction and position across a cut, so the viewer does not have to search.
- Use a plain cut unless a transition means something. A dissolve says that time passed. A decorative wipe says nothing.
- Let the sound cross the cut. The next speaker heard slightly before they appear, or the last one heard slightly after, joins two shots that would otherwise jump.
- Cover a cut inside someone's speech only when the shortened version keeps their meaning ([audio](audio.md)).

## Decide Who Leads

| Leads | Used for | Order of work |
|---|---|---|
| Speech | Explanations, lessons, narrated demonstrations | Finish the speech, measure each line's length and the time of its key words, then make each scene fit |
| Action | Real events, demonstrations, movement | Finish the picture, note the frame of each event, then place the sounds on those frames |
| Music | Pieces cut to a beat | Choose the music, work out the beat, then place the cuts |

**Speech leads.** The picture of a thing appears as its name is spoken. A picture that comes late reads as a fault, and one that comes early gives the point away. Take the times from the speech itself, by listening or from a transcript with word times, and use the same times for the captions.

**Action leads.** An impact is heard on the frame where the things touch. For an animation that frame is known: its number divided by the frame rate is the time of the sound.

**Music leads.** One beat lasts 60 ÷ tempo seconds. At 120 beats a minute and 30 frames a second that is 0.5 s, or 15 frames. When a beat does not fall on a whole frame, compute each cut from the start of the music and round it, so the rounding does not add up.

When a line of speech, a scene or the music changes, everything timed to it is out of date: the scene lengths, the effects, the captions, the chapter marks and the description.

## How Exact Sync Has to Be

| Source | Sound early | Sound late |
|---|---|---|
| Finished program, [EBU R 37](https://tech.ebu.ch/docs/r/r037.pdf) | at most 40 ms | at most 60 ms |
| Each single step of the work, the same document | at most 5 ms | at most 15 ms |
| Where viewers begin to notice, [ITU-R BT.1359-1](https://www.itu.int/rec/R-REC-BT.1359) | about 45 ms | about 125 ms |

Early sound is noticed sooner than late sound. One frame lasts 33 ms at 30 frames a second and 42 ms at 24, which is already more than the limit for early sound. Aim for the exact frame.

These figures are about lips and speech. Clicks, taps and impacts are at least as demanding.

## Find a Sync Error

Measure it at two points, near the start and near the end, on the delivered file:

- **The same error at both points** is a shift. One stream starts late, or a delay was added.
- **An error that grows** is drift. The frame rate or the sample rate was read wrongly, or the source had a variable frame rate.

To test a whole chain of tools without material, put a one-frame white flash and a one-frame tone at the same moment near the start and near the end of a test file, run it through the chain, and measure when each arrives ([recipes](ffmpeg-recipes.md)). For real footage use something that can be seen and heard at once: a clap, a door, or a word that closes the lips.

## Fix a Sync Error

- **Shift:** move the whole sound by the measured amount, then measure again.
- **Drift:** correct the cause, which is the declared rate or the variable frame rate. Stretching the sound to fit is the last resort, except for the second recorder below.
- **A second recorder:** line up the clap at the start, then measure the clap at the end. Two devices never run at exactly the same speed, so a long take drifts. Correct it by the measured ratio, or cut the take into shorter parts and line up each one.
- **One scene only:** the scene's own timing is wrong. Fix it in the storyboard's times and not with a hidden offset.

## Keep the Quality

- Work from the originals, and use a lossless or high-quality format between steps. Every lossy compression removes something for good, so do it once, at the end.
- A cut without re-encoding is fast and loses nothing, but it can only begin at a frame that is stored whole. The result can start earlier than asked and be longer than asked. Re-encode when the cut has to be exact.
- Do not enlarge a small picture and call it high resolution, and do not raise a low frame rate by inventing frames without saying so.
- Fade the sound for a few milliseconds at each join, so it does not click.
