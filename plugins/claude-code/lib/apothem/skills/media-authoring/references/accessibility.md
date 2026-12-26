# Accessibility of Media

Read at step 2 of the [`media-authoring`](../SKILL.md) skill for planning, and at step 6 for making and checking. The criteria are those of [WCAG 2.2](https://www.w3.org/TR/WCAG22/), with practice from the W3C guide [Making Audio and Video Media Accessible](https://www.w3.org/WAI/media/av/). Pages that carry the media also meet the rows of `skills/ui-design/references/rule-catalog.md`.

## Contents

- [What Each Piece Needs](#what-each-piece-needs)
- [Captions](#captions)
- [Transcript](#transcript)
- [Description of What Only the Picture Shows](#description-of-what-only-the-picture-shows)
- [Motion and Flashing](#motion-and-flashing)
- [Sound That Starts by Itself](#sound-that-starts-by-itself)
- [Text on Screen](#text-on-screen)
- [Other Languages](#other-languages)

## What Each Piece Needs

For recorded material:

| Piece | Needed | Criterion and level |
|---|---|---|
| Audio alone | A transcript | 1.2.1, A |
| Video or animation without sound | A text alternative, or a sound track that says the same | 1.2.1, A |
| Video or animation with sound | Captions | 1.2.2, A |
| The same, when the picture shows something the sound does not say | Description in the sound, or at level A a full text alternative instead | 1.2.5, AA and 1.2.3, A |
| Live video with sound | Live captions | 1.2.4, AA |

A decorative clip that says nothing needs none of these. When a piece needs no captions or no description, say so beside it, or people will think it was forgotten.

Give a transcript with video too. People who cannot see or hear read it in braille, and everyone can search it.

## Captions

A cue is one caption with its start and end time.

- Write what is said, who says it when that is not visible, and every sound that matters: `[door slams]`, `[quiet piano]`.
- **Correct automatic captions by listening.** The W3C guide says that uncorrected ones do not meet the need unless they are confirmed to be fully accurate. Check names, numbers, negations and technical words first. When a script exists, start from the script and only take the times from the speech.
- **Speed.** The [BBC guidelines](https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/) recommend 160 to 180 words a minute, about 0.33 to 0.375 s for each word. When speech is faster, keep the words and let the cue stay a little longer where there is room.
- **Length on screen.** The [Netflix guide](https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617) keeps each cue between 5/6 of a second and 7 seconds.
- **Lines.** Two at most, and three in an upright 9:16 picture. The BBC guide works with lines of about 37 characters in a wide picture and about 25 in an upright one. Other scripts have other limits, so use the guide for the language.
- Break lines and cues where a speaker would pause. Do not split a name or a number.
- Start a cue with the speech, and change it at a cut where that is possible. Leave either no gap between two cues or a gap of at least one second, because shorter ones flicker.
- Keep captions clear of faces, on-screen text and a phone app's own buttons.
- Deliver them as a separate file. WebVTT is the common format on the web, and SRT and TTML are also in use. Add a version with the captions drawn into the picture only where the player cannot show a file, or where the piece plays silent by default.

## Transcript

The transcript has the speech, the speakers and the sounds that matter, in the order they come. A descriptive transcript also has what the picture shows, and can be made from the captions and the storyboard's `picture` column. It is a page people can read, search and print, with headings at the chapter marks.

## Description of What Only the Picture Shows

The cheapest description is a narrator who says it: "The red bar is now twice as long as the blue one". Write the script that way from the start and no second version is needed.

When the sound does not say it, add a spoken description in the pauses, in a different voice. Where the pauses are too short, make a second version of the video with room for it. Browsers and players differ in whether they read a separate description file aloud, so check the player before relying on one.

Describe what a viewer needs to follow the point. That includes text on the screen.

## Motion and Flashing

- **Nothing flashes more than three times in any one second** (2.3.1, A). WCAG allows small or dim flashes beyond that. Do not use the exception, and cut or slow the passage. Strobe light, lightning, quick white cuts and fast stripes all count. A filter that softens flashes lowers the risk and proves nothing. Material that must keep fast flashes is tested with a photosensitivity analysis tool made for that purpose.
- **Motion that starts by itself, lasts longer than five seconds and stands beside other content can be paused, stopped or hidden** (2.2.2, A). Repeats count towards the five seconds.
- **Respect the reduced-motion setting.** Show a still that carries the point, and let the person start the motion. The setting does not replace the pause control, because many people never set it.
- Avoid large movements of the whole picture, such as fast zooms, spins and shaking. They make some people ill. When the shot needs one, keep it slow and short.

## Sound That Starts by Itself

Do not start sound without the person asking for it. Where it must, and it lasts longer than three seconds, there is a way to pause it, stop it or turn it down apart from the system volume (1.4.2, A). A clip that plays silent by default makes sense without its sound.

## Text on Screen

Text reaches a contrast of 4.5:1 against what is behind it, or 3:1 when it is large (1.4.3, AA), at the worst frame it crosses. Put a plain area behind it when the picture moves. Check the size on the smallest screen the audience uses. Meaning is not carried by color alone (1.4.1, A).

## Other Languages

Subtitles translate speech for people who can hear it, and captions carry all sound for people who cannot. One does not replace the other. A translated voice is a separate track or file, and its timing changes, so every row of the storyboard is checked again. Have someone who speaks the language check the result.
