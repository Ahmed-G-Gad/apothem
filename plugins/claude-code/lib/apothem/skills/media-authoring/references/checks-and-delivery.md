# Checks and Delivery

Read at steps 7 and 8 of the [`media-authoring`](../SKILL.md) skill, and for `--mode check`. Commands for the measured rows are in [recipes](ffmpeg-recipes.md).

## Contents

- [Four Kinds of Check](#four-kinds-of-check)
- [Checks for Every File](#checks-for-every-file)
- [Checks for Picture](#checks-for-picture)
- [Checks for Sound](#checks-for-sound)
- [Checks for Picture and Sound Together](#checks-for-picture-and-sound-together)
- [Improve in Rounds](#improve-in-rounds)
- [Deliver for the Destination](#deliver-for-the-destination)
- [Rights and Labels](#rights-and-labels)
- [The Delivery Package](#the-delivery-package)

## Four Kinds of Check

Check the delivered file, after its last encoding. Mark each check with its kind, because one kind does not stand in for another:

| Kind | Proves | Does not prove |
|---|---|---|
| Measured | Duration, size, rates, loudness, peaks, sync, silence | That it looks or sounds right |
| Looked at | What single frames show: layout, text, contrast, broken frames | That the movement between them looks right |
| Listened to | Words, tone, clicks, balance | Anything about the picture |
| Left for a person | The whole piece at normal speed, with sound, on a real device | Nothing until someone has done it |

Say plainly which kinds the host allowed, and how much of the piece they covered:

- An assistant that opens a video usually sees some of its frames. That is "looked at 12 of 1,800 frames". It is not "watched".
- Turning speech into text measures the words. It is not listening. Only write "listened to" when the sound itself was played to a person, or given to a model that takes sound and not text.
- With frames and no sound, write "measured and looked at, not listened to".

## Checks for Every File

- The file plays from start to end without an error, and its length is the length in the brief.
- Frame size, frame rate, codec, pixel format, sample rate and channels are what the destination asks for.
- Names, numbers, dates and spelling match the storyboard file, in the picture, the speech, the captions and the title.
- Every claim shown or spoken has a source, and nothing private is visible or audible: a screen recording shows open tabs, notifications, addresses and keys.

## Checks for Picture

1. **One sheet of frames** spaced evenly over the piece. It shows order, repetition, and scenes that look alike.
2. **The frames on both sides of every cut**, at full size. Flash frames, empty frames and a wrong first pose are found here.
3. **Every frame of the fastest movement.** Look for jumps, sliding contact, parts that come loose, and text that shakes.
4. **The first and the last frame.** Each makes sense alone.
5. **Two full cycles of a loop.** Compare the seam with any other pair of neighboring frames.
6. **Black, frozen and flashing stretches**, measured, and then looked at to see whether they are meant.
7. **Text on the smallest screen** the audience uses, at its worst background.

## Checks for Sound

1. **The whole piece once without stopping**, then every join.
2. **Loudness and true peak**, measured on the delivered file against the destination's target.
3. **Silences**, measured. A gap nobody planned is often a missing line.
4. **Speech against the script.** Turn the speech back into text and compare. It finds missing and repeated words, and it does not judge stress or tone.
5. **Phone speaker, headphones and mono.** Every word is understood on each.

## Checks for Picture and Sound Together

1. **Sync at two points**, near the start and near the end, against the limits in [editing and sync](editing-and-sync.md).
2. **Each named thing is on screen when it is named.** Take the time of the word and look at that frame.
3. **Sound off.** The point still arrives through the picture and the captions.
4. **Picture unseen.** The point still arrives through the sound, or through the description.
5. **Captions against the speech**: every word, the right speaker, start and end times, and no caption over a face or over text.
6. **Pause, stop and mute work**, and the reduced-motion form carries the point.

## Improve in Rounds

A long list of small faults hides the one that spoils the piece. In each round:

1. Look at the whole, then name the single worst fault: the one a viewer would mention first.
2. Fix its cause. A storyboard fault is fixed in the storyboard.
3. Make the new version beside the old one, from the same brief and material.
4. Compare the two. Keep the new one only when it is better, and check that nothing else got worse.

Stop at the number of rounds agreed in the brief. Playing to the end, the limit on flashing, access and rights are not part of the count: they pass, or the piece is not finished. The maker of a piece stops seeing its faults, so someone who was not told what changed is the better judge of old against new: a person, or a separate reviewer when the user asked for one. Show the two without saying which is newer. When neither is available, say that the maker did the comparison.

## Deliver for the Destination

Look up the destination's current limits on the day: length, size, shape, codec, loudness and caption format. Deliver what it recommends, because the platform compresses the file again and a good input survives that better.

| Destination | What usually matters |
|---|---|
| A web page | A file that starts before it has fully loaded, a poster frame, captions as a separate file, and the page duties in `skills/ui-design/references/imagery-and-data.md` |
| A video platform | The original frame rate and size, a high bit rate, captions uploaded as a file, a title, a description and a thumbnail that is true to the piece |
| A podcast | The loudness target, chapter marks, a transcript, a cover picture and episode notes |
| A talk or a room | A local copy, the sound tested on the room's speakers, and a still for each scene in case it does not play |
| An archive or a later edit | The highest-quality master, the separate sound parts and the editable sources |

As an example, [YouTube's recommended upload settings](https://support.google.com/youtube/answer/1722171), read on 2026-12-26, ask for an MP4 with its index at the front, H.264 High profile with 4:2:0 color, progressive frames at the recorded frame rate, about 8 Mbit/s for 1080p (12 at high frame rates), and 48 kHz sound at 384 kbit/s for stereo. The same page asks for no edit lists, which are notes in the file that shift where each stream starts.

## Rights and Labels

- **Rights list.** One line for every outside picture, clip, voice, font, sample and piece of music: title, author, source, license, and what it allows. A piece without a line is not delivered as cleared.
- **People.** Each recognizable person agreed to this use. Children need a guardian's agreement.
- **Say what was made or changed.** Where a person, a voice, a place or an event looks or sounds real and was generated or altered, tell the audience, in the piece or beside it. Do not remove provenance data that a tool wrote into the file.
- **Look up the rules on the day.** Platforms have their own labels for altered material, and some laws require one. In the European Union, the duty to disclose deep fakes in image, audio and video has applied since 2 August 2026 ([Regulation (EU) 2024/1689, Article 50](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)). Whether it covers a given piece is a legal question. Name it and leave it to the user.

## The Delivery Package

| Item | Holds |
|---|---|
| Finished file or files | One per destination, named with the piece, the shape and the language |
| Captions, transcript, description | Separate files, or the line that says why one is not needed |
| Poster or cover | A still taken from the piece |
| Editable sources | Script, storyboard, edit list, project files, separate sound parts, code and its settings |
| Rights list | As above |
| Check record | Each check, its kind, its result and its date, with the tool versions that made the files |

A person who has only the package can make the piece again. When a source cannot be handed over, for example because of its license or size, say where it is and how to get it.
