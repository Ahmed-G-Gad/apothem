# Planning, Script and Storyboard

Read at step 2 of the [`media-authoring`](../SKILL.md) skill. It turns a brief into a script and a storyboard with real times. The picture, the sound, the captions and the description are all made from them.

## Choose What Stays In

A piece is taken in once, so follow the rule in `rules/visual-leverage.md` §1A: two or three ideas, one per scene, in everyday words. Write the one-sentence point at the top of the script. Every scene either serves it or goes. What was cut can go in writing beside the piece.

The first seconds say what this is and why it is worth the time. The end repeats the one thing to remember, or names the one thing to do.

## Study the Real Thing First

Before drawing or animating something that exists, look at it: photographs, recordings, a measurement, or the product itself. Write down its size, its speed and the order in which its parts move, with units. "A door 2 m high that closes in 1.5 s" can be drawn and checked. "A door that closes smoothly" cannot.

Record where each reference came from. A reference is for studying; using it in the piece needs the right to use it.

## Write the Script in Two Columns

What is heard and what is seen are written side by side, so that neither repeats nor contradicts the other:

| Time | Heard | Seen |
|---|---|---|
| 0:00 to 0:06 | "Your secret key never leaves this phone." | A phone. A key appears inside it and stays there. |
| 0:06 to 0:14 | "The website only gets a signature, and it is different each time." | The phone sends a mark across. A second mark follows, with another shape. |

Write speech for the ear:

- Short sentences, one thought each. Read them aloud and rewrite where you stumble.
- Name the thing. "The green lever" works for someone who cannot see the screen, and "this one here" does not.
- Say numbers the way people say them, and only those that matter.
- Below the table, list how each unusual name, acronym and unit is pronounced.

On-screen text names or numbers what is being said. It does not print the narration word for word: that is what captions are for.

## Get the Timing From a Real Reading

Do not plan speech from an average speaking rate. Have the voice that will be used read one paragraph, time it, and scale from that. Then add the pauses. A scene with narration lasts as long as its speech plus the time a viewer needs to look at what changed.

Add up the rows. When the total is longer than the agreed length, cut an idea. Speeding up the voice loses the listener.

## Draw the Storyboard

Keep one row per shot in a text file that can be compared between versions:

| Field | Holds |
|---|---|
| `id` | A short stable name, used in file names |
| `start`, `length` | Seconds, from the measured reading. The script's `Time` column is rewritten from these |
| `picture` | What is in the frame, and where the eye should be |
| `motion` | What moves, from where to where, and what makes it move |
| `sound` | Speech, music, effects, or silence on purpose |
| `leads` | Speech, action or music: what the rest of the scene is timed to |
| `text` | Words on screen |
| `made from` | The source file, and the license when it is someone else's |

This file is the single source for names, times and wording. Captions, chapter marks and the description are written from it. When a row changes, everything made from that row is out of date until it is made again or confirmed (`rules/propagation.md`).

## Rough Version, Then One Finished Sample

1. Put the storyboard pictures on screen for their real lengths with a scratch voice. A synthetic or phone recording is enough.
2. Look at it from start to end, once, at normal speed. Ask whether the point arrives, where attention drops and which scene could go.
3. Finish one short scene completely, picture and sound, and agree it. It settles color, line, voice, music and pace for the rest.

When two versions are compared, give both the same brief, length and material. Otherwise the comparison tests the brief and not the version.
