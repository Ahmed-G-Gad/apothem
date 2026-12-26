# Animation

Read at step 4 of the [`media-authoring`](../SKILL.md) skill when something drawn or modeled has to move. Motion inside an interface follows `skills/ui-design/references/interaction-and-motion.md` instead.

## Contents

- [Live or Rendered](#live-or-rendered)
- [Compute Every Frame From Time](#compute-every-frame-from-time)
- [Movement That Reads](#movement-that-reads)
- [Movement That Looks Real](#movement-that-looks-real)
- [Loops](#loops)
- [Animated Data](#animated-data)
- [Which File to Make](#which-file-to-make)

## Live or Rendered

| | Live | Rendered |
|---|---|---|
| Plays | Drawn on the viewer's machine as it runs | Frames made once and stored in a video file |
| Choose it when | The viewer changes something, or the size and text must adapt | Quality matters more than interaction, or it must play anywhere |
| Budget | One frame's time on the slowest machine it must run on: 1000 ÷ 60 ≈ 16.7 ms at 60 frames a second | Render time agreed in the brief |
| Must also have | A still end state without script, a pause control, a reduced-motion form | A poster frame, and a player with controls |

Measure a live animation on a machine like the audience's. A rendered one is measured by how long one finished frame takes, multiplied by the number of frames, before the full render starts.

## Compute Every Frame From Time

Whatever the tool, the picture at a moment is a function of that moment. Then any frame can be made again, frames can be rendered in any order, and the sound can be placed to the exact frame.

- Time is `frame ÷ frame rate`, never the clock of the machine that renders.
- Random placement uses a fixed seed. A simulation advances by a fixed step and is stored, so frame 300 does not depend on how fast frame 299 was drawn.
- Fonts, images and data are loaded before frame 0.
- Colors, sizes, names and times are read from one shared place, so a correction is made once.

One self-contained page can serve both forms: a `renderAt(t)` function draws the picture for second `t`, the page calls it from the browser's animation timer when a person watches, and a script calls it frame by frame when a file is made.

```js
const LENGTH = 8;    // seconds
const LOOP = false;
const STILL_AT = 4;  // the second whose picture says most by itself
function renderAt(t) { /* draw the picture for second t, and nothing else */ }

const rendering = new URLSearchParams(location.search).has('render');
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
if (rendering) {
  document.documentElement.classList.add('rendering');  // the stylesheet hides the controls
  renderAt(0);
} else if (still) {
  renderAt(STILL_AT);
} else {
  let start;
  requestAnimationFrame(function step(now) {
    start ??= now;
    const t = (now - start) / 1000;
    renderAt(LOOP ? t % LENGTH : Math.min(t, LENGTH));
    if (LOOP || t < LENGTH) requestAnimationFrame(step);
  });
}
```

This is the core only. A page people see also needs the play and pause control that [accessibility](accessibility.md) asks for, and it stays available beside the still. In a JavaScript module, add `window.renderAt = renderAt`, or the script outside cannot call it.

To test the rule, render the same frames twice and compare the files byte for byte. A difference means something still depends on the clock, on chance or on loading order. Rendering on a graphics card can also differ in the last bit; compare pictures by eye or by a similarity score there.

## Movement That Reads

- **Every movement has a job.** It shows a cause, a change, an order or a place to look. Remove the rest.
- **One thing at a time.** Move one object or one group. When two must move, the viewer needs to see that they belong together.
- **Hold still after each change.** Give people time to see where things ended up. On-screen text stays at least as long as a caption with the same number of words ([accessibility](accessibility.md)), and longer when something else moves beside it.
- **Start and end on a picture that makes sense by itself.** The first frame is often the poster, and the last is what stays.
- **Keep things where they were.** An object that leaves on the right does not return from the left, and a part keeps its color and name in every scene.

## Movement That Looks Real

- **Give scale.** Speed looks wrong when size is unknown. A drop from 1 m takes √(2 × 1 ÷ 9.81) ≈ 0.45 s. Slower, and the object looks huge or weightless.
- **Let things speed up and slow down.** Something pushed or lifted starts slowly and settles. Constant speed is for wheels, conveyors, clocks and scrolling.
- **Keep contact.** Feet, wheels and hands stay fixed to what they touch while they carry weight. Sliding contact is the fault viewers notice first.
- **Let one movement follow from another.** The arm moves, then the hand, then what it holds.
- **Fast movement needs more frames or motion blur.** Otherwise it breaks into separate pictures.

Take the numbers from the reference study in [planning and script](planning-and-script.md), not from taste.

## Loops

The last frame leads into the first, and the first frame is not repeated at the end. Give every repeating part a period that divides the loop's length. Watch at least two full cycles: a jump at the seam and a part that drifts are both invisible in single frames.

## Animated Data

An animated chart meets `skills/research-suite/references/figure-integrity.md` like a still one. Axes and color scales stay fixed while the data moves, the current date or step is always shown, and values made up between two measurements are labeled as interpolated. Give the final state as a still as well, because nobody can compare two moments they cannot see together.

## Which File to Make

| Form | Good for | Watch for |
|---|---|---|
| Code or vector scene that plays live | Interaction, sharp text at any size, small files | Needs its own pause control and reduced-motion form |
| Video file | Anything with sound, long pieces, playback everywhere | Text turns soft when it is scaled |
| Animated image (GIF, animated WebP or PNG) | A few silent seconds where video cannot be embedded | No sound and no built-in way to pause it, so keep it to 5 seconds without repeating, or offer the still |
