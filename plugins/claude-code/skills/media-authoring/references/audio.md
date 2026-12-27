# Audio

Read at step 4 of the [`media-authoring`](../SKILL.md) skill for anything people listen to: a podcast, a narration, a lesson, a guided exercise, or the sound of a video.

## Contents

- [Keep the Parts Apart](#keep-the-parts-apart)
- [Audio With No Picture](#audio-with-no-picture)
- [Record or Generate Speech](#record-or-generate-speech)
- [Edit Speech](#edit-speech)
- [Music and Effects](#music-and-effects)
- [Mix](#mix)
- [Loudness](#loudness)

## Keep the Parts Apart

Speech, music, effects and room sound each stay in their own file until the last step. Then one line can be recorded again, the music can be changed, and a version without music or in another language costs little. Keep the unedited recordings.

Work in an uncompressed or lossless format, at 48 kHz when the sound goes with a picture, and compress once, at delivery.

## Audio With No Picture

- Say everything the listener would otherwise see: who is speaking, where they are, what is on the page or in the hand.
- Say what is coming, and say when the subject changes. A listener cannot glance back at a heading.
- Give numbers one at a time, and compare them with something familiar.
- Add chapter marks for anything longer than a few minutes, from the storyboard's rows.

## Record or Generate Speech

**Recording.** Use a quiet room with soft surfaces, one microphone at one distance, and a test of a few sentences before the real reading. Record at least ten seconds of the empty room as well: it fills the gaps between cuts, where digital silence would sound like a fault.

**Generating.** A synthetic voice is a tool choice like any other.

- Use one file per sentence or paragraph, so one line can be replaced.
- Keep the voice, the settings and the tool version the same across the piece, and record them.
- Check names, numbers, units, abbreviations and foreign words by listening. Correct the script's pronunciation list and generate the line again.
- Read the generated speech back as text and compare it with the script. This finds dropped and repeated words. It does not find wrong stress or an unnatural tone.

**Whose voice.** Copying a real person's voice needs that person's permission for this use. Generated speech that could be taken for a real person is labeled ([checks and delivery](checks-and-delivery.md)).

## Edit Speech

Work in this order, because each step changes what the next one hears: choose what stays, cut, clean, set the level, mix.

- Cut in a pause or before a consonant, and join with a fade of a few milliseconds. A bare cut clicks.
- Leave breaths and short pauses in. Speech with every pause removed tires the listener.
- Make the voice clear and even: cut the rumble below the voice, turn down a harsh or boomy range, and use gentle compression so that quiet words are heard. Stop as soon as it can be heard working.
- Remove noise lightly, and compare with the original at the same loudness. Watery or hollow speech is worse than a faint hum.
- **Never cut a person into saying something else.** Keep the order of the argument, keep the conditions attached to a claim, and mark or announce a cut that joins separate answers. Keep the list of cuts with the full recording.

## Music and Effects

Music sets a mood and marks a change of scene. It drops or stops when something important is said, and it does not start just because there is a silence. An effect belongs to a visible or described event and lands on it.

Every piece of music, effect, voice and sample has a line in the rights list: title, author, source, license, and what the license allows. "Royalty-free" describes payment and does not state permission for every use, so read the license.

## Mix

Speech comes first. Set it, then bring the music up until it can just be noticed, and lower it further under speech.

For speech that people must follow, aim to keep the background at least 20 dB below it, apart from sounds of one or two seconds. That is WCAG 2.2 success criterion 1.4.7, level AAA, for audio that is mainly speech, and it is a sound target under narration too. Check it by measuring the speech and the lowered background separately over the same spoken passage, because the finished mix no longer shows the difference. This also works when the host cannot play sound.

Listen on a phone speaker and on headphones, and once in mono. Words that vanish on a phone are too quiet or too low. An instrument that vanishes in mono has its two channels working against each other.

## Loudness

Loudness is how loud the whole piece sounds, measured in LUFS, which some documents call LKFS. The true peak is the highest point the sound wave reaches, also between two samples, measured in dBTP. A piece can have high peaks and still sound quiet, so both are measured.

Measure the file that is delivered. A one-channel file reads 3 LU lower than the same sound at the same level in two channels.

Destinations publish their own targets. Look up the current one for the destination on the day. These were read on 2026-12-26:

| Destination | Loudness | True peak at most |
|---|---|---|
| Broadcast in Europe, [EBU R 128 of November 2023](https://tech.ebu.ch/docs/r/r128.pdf) | −23.0 LUFS. ± 1.0 LU is allowed where the target cannot be reached in practice, such as live, and ± 0.2 LU for measuring error | −1 dBTP |
| [Apple Podcasts](https://podcasters.apple.com/support/893-audio-requirements) | about −16 LKFS ± 1 | −1 dBFS |

Broadcast in the United States follows ATSC A/85, which was [revised in July 2026](https://www.tvtechnology.com/standards/atsc-updates-industry-audio-loudness-guidance). Take its figures from the current edition.

Where the destination publishes none, use −16 LUFS with peaks at −1 dBTP for something people play on phones and computers, keep to it for every file in the series, and state it.

1. Measure the finished mix.
2. The gain is the target minus the measured loudness. A mix at −19.0 LUFS needs +3.0 dB to reach −16.
3. Add the same gain to the measured peak. When the sum stays under the limit, apply the plain gain and nothing else.
4. When it does not, lower the few loud moments with a limiter, a tool that holds back everything above a set level, or accept a quieter piece. A limiter that works all the time makes speech flat and tiring.
5. Measure again **after** the final compression, because encoding moves the peaks.

An automatic loudness tool is convenient on long files. It can miss the target on short ones, and it can move the level up and down during the piece without saying so. Measure its result and read what it reports.
