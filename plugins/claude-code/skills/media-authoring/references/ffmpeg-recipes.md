# FFmpeg Recipes

Read when the project or the machine has [FFmpeg](https://ffmpeg.org/) and the [`media-authoring`](../SKILL.md) skill needs to measure, cut, mix or encode. Another tool that gives the same result serves as well.

Each command was run on FFmpeg 6.1.1 on 2026-12-26, and its options were compared with the current [documentation](https://ffmpeg.org/documentation.html). The newest stable release that day was 9.1. Run `ffmpeg -version` first, and `ffmpeg -h filter=<name>` when a filter is refused. File names, times and levels are examples to replace. The commands are written for a POSIX shell.

FFmpeg asks before it overwrites a file, and that question can stall a run nobody watches. There, add `-nostdin` with `-n` to stop instead, or with `-y` to overwrite.

## Contents

- [Read the Properties](#read-the-properties)
- [Prepare the Sources](#prepare-the-sources)
- [Cut and Join](#cut-and-join)
- [Mix](#mix)
- [Set the Level](#set-the-level)
- [Join Picture, Sound and Captions](#join-picture-sound-and-captions)
- [Export a Podcast](#export-a-podcast)
- [Measure Sync](#measure-sync)
- [Look at the Picture](#look-at-the-picture)
- [Find Faults](#find-faults)
- [Render Frames From a Page](#render-frames-from-a-page)

## Read the Properties

```sh
ffprobe -v error -show_entries "format=duration,bit_rate:stream=codec_type,codec_name,width,height,avg_frame_rate,r_frame_rate,pix_fmt,color_transfer,field_order,sample_rate,channels,start_time,duration:stream_side_data=rotation" -of json in.mp4
ffmpeg -v error -i in.mp4 -f null -
```

The second command decodes the whole file and prints nothing when no error is found. In the first one, look for:

| What it says | What it means |
|---|---|
| `avg_frame_rate` and `r_frame_rate` differ | The frame rate probably varies |
| `color_transfer` is `arib-std-b67` or `smpte2084` | High dynamic range (HDR) |
| `field_order` is `tt`, `bb`, `tb` or `bt` | Interlaced: each frame holds two half pictures |
| `rotation` is not 0 | The picture is stored on its side. Re-encoding turns it upright by itself |

## Prepare the Sources

```sh
ffmpeg -i phone.mp4 -vf "fps=30" -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a pcm_s16le -ar 48000 phone-30.mov
```

This gives a constant frame rate and uncompressed sound at 48 kHz for the work that follows. For interlaced material put `bwdif=mode=send_frame` before `fps`.

HDR material turned into an ordinary file without conversion looks gray and flat. This converts it, and was tested on an `arib-std-b67` (HLG) picture. It needs a build with `zscale`:

```sh
ffmpeg -i hdr.mp4 -vf "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -c:v libx264 -crf 16 -c:a copy sdr.mp4
```

Look at the result beside the original, because a bright scene can need another `tonemap` setting.

## Cut and Join

A fast cut copies the stored frames and starts at a frame stored whole, so it can be longer than asked. In the test a 3.000 s cut came out as 3.134 s of picture. The second form re-encodes and gave 3.000 s.

```sh
ffmpeg -ss 3.4 -to 6.4 -i in.mp4 -c copy fast.mp4
ffmpeg -ss 3.4 -to 6.4 -i in.mp4 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k exact.mp4
```

Join the parts of an edit list in one pass, with a 10 ms fade at each end of the sound:

```sh
ffmpeg -i in.mp4 -filter_complex "
[0:v]trim=1:3,setpts=PTS-STARTPTS[v1];
[0:a]atrim=1:3,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=1.99:d=0.01[a1];
[0:v]trim=6:9.5,setpts=PTS-STARTPTS[v2];
[0:a]atrim=6:9.5,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=3.49:d=0.01[a2];
[v1][a1][v2][a2]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k joined.mp4
```

For speech alone, `acrossfade=d=0.01:c1=tri:c2=tri` joins two parts and shortens the result by the length of the fade.

## Mix

Make the speech clear and even first. These are starting values for a spoken voice, to be judged by ear. `makeup=2` gives back the 6 dB that the compressor takes away:

```sh
ffmpeg -i voice-raw.wav -af "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=10:release=200:makeup=2" -c:a pcm_f32le voice.wav
```

Make a copy of the music that drops while the voice speaks. `12` is the length of the piece in seconds, and `volume` sets the music before it is lowered:

```sh
ffmpeg -i voice.wav -i music.wav -filter_complex "
[1:a]volume=0dB,aformat=channel_layouts=stereo[m];
[0:a]aformat=channel_layouts=stereo,apad[key];
[m][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[low]" \
  -map "[low]" -t 12 -ar 48000 -c:a pcm_f32le music-low.wav
```

Measure both over the same stretch of speech, here seconds 1 to 5. In the test the voice was at −17.0 LUFS and the music at −36.7, a gap of 20 dB. When the gap is too small, lower `volume` and run it again. The music drops less under a quiet voice, so repeat this after any change to the voice.

```sh
ffmpeg -hide_banner -nostats -i voice.wav -af "atrim=1:5,ebur128" -f null - 2>&1 | grep "I:" | tail -1
ffmpeg -hide_banner -nostats -i music-low.wav -af "atrim=1:5,ebur128" -f null - 2>&1 | grep "I:" | tail -1
```

Then join them, with the voice at its own level (`normalize=0`). The 32-bit format (`pcm_f32le`) keeps peaks above full scale, which 16 bits would cut off before the level is set:

```sh
ffmpeg -i voice.wav -i music-low.wav -filter_complex "
[0:a]aformat=channel_layouts=stereo,apad=whole_dur=12[v];
[v][1:a]amix=inputs=2:duration=first:normalize=0[mix]" -map "[mix]" -ar 48000 -c:a pcm_f32le mix.wav
```

## Set the Level

Measure loudness and true peak. The summary comes at the end:

```sh
ffmpeg -hide_banner -nostats -i mix.wav -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p'
```

Reach the target with a plain gain where the peak allows it. A mix at −19.0 LUFS needs 3 dB to reach −16:

```sh
ffmpeg -i mix.wav -af "volume=3.0dB" -ar 48000 level.wav
```

Where the peak would pass the limit, add a limiter. The higher sample rate catches peaks that fall between samples, `latency=1` keeps the sound in its place, and `limit=0.8` is −1.9 dB:

```sh
ffmpeg -i mix.wav -af "volume=9dB,aresample=192000,alimiter=limit=0.8:level=false:latency=1,aresample=48000" limited.wav
```

`loudnorm` can do the same in two passes. Copy the numbers that the first pass prints into the second:

```sh
ffmpeg -hide_banner -nostats -i mix.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null -
ffmpeg -hide_banner -i mix.wav -af "loudnorm=I=-16:TP=-1.5:LRA=20:measured_I=<input_i>:measured_TP=<input_tp>:measured_LRA=<input_lra>:measured_thresh=<input_thresh>:offset=<target_offset>:linear=true:print_format=json" -ar 48000 level.wav
```

Read `normalization_type` in what the second pass prints. `linear` means one gain for the whole piece. `dynamic` means that the level was moved up and down, and `loudnorm` changes to it without a warning when `LRA` is lower than the measured `input_lra`, or when the peak would pass `TP`. In the test a mix with an `input_lra` of 17.6 changed to `dynamic` at `LRA=11` and stayed `linear` at `LRA=20`. Measure the result either way.

## Join Picture, Sound and Captions

```sh
ffmpeg -i picture.mp4 -i level.wav -i captions.vtt -map 0:v:0 -map 1:a:0 -map 2:s:0 \
  -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 \
  -c:s mov_text -metadata:s:s:0 language=eng -movflags +faststart out.mp4
```

`+faststart` moves the index to the front, so a browser can start before the file has fully loaded. An MP4 caption track drops the speaker names that WebVTT keeps in `<v Name>` tags, so deliver the `.vtt` file as well.

Draw the captions into the picture for a place that cannot show a file, and make a WebM where the page wants one. Both start again from the finished parts, because `out.mp4` has already lost some quality:

```sh
ffmpeg -i picture.mp4 -i level.wav -map 0:v:0 -map 1:a:0 -vf "subtitles=captions.vtt" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart burned.mp4
ffmpeg -i picture.mp4 -i level.wav -map 0:v:0 -map 1:a:0 -c:v libvpx-vp9 -crf 32 -b:v 0 -row-mt 1 -c:a libopus -b:a 128k out.webm
```

For a destination that wants no edit list, add `-use_editlist 0`. In the test, picture and sound then both started 67 ms later and stayed together.

## Export a Podcast

Write the title and the chapters in a text file, with times in milliseconds:

```text
;FFMETADATA1
title=Water filters
[CHAPTER]
TIMEBASE=1/1000
START=0
END=5000
title=What is inside
[CHAPTER]
TIMEBASE=1/1000
START=5000
END=12000
title=Changing it
```

```sh
ffmpeg -i level.wav -i chapters.txt -map 0:a -map_metadata 1 -map_chapters 1 -c:a aac -b:a 128k -movflags +faststart episode.m4a
ffmpeg -i level.wav -i chapters.txt -map 0:a -map_metadata 1 -map_chapters 1 -c:a libmp3lame -b:a 128k episode.mp3
```

Not every player shows chapters from the file, so put the times in the episode notes too.

## Measure Sync

Make a 60 s test file with a one-frame flash and a tone that start together at 1 s and at 59 s, and run it through the chain of tools to be tested:

```sh
ffmpeg -f lavfi -i "color=black:s=320x180:r=30:d=60,drawbox=c=white:t=fill:enable='between(n,30,30)+between(n,1770,1770)'" \
  -f lavfi -i "sine=f=1000:r=48000:d=60:samples_per_frame=48,volume=0:enable='not(between(t,1,1.0333)+between(t,59,59.0333))'" \
  -c:v libx264 -pix_fmt yuv420p -c:a pcm_s16le marker.mov
```

Read when each flash and each tone arrives. Each `silence_end` is the start of a tone, except a last one at the end of the file:

```sh
ffprobe -v error -f lavfi -i "movie=result.mov,signalstats" -show_entries frame=pts_time:frame_tags=lavfi.signalstats.YAVG -of csv=p=0 | awk -F, '$2>120{print $1}'
ffmpeg -hide_banner -nostats -i result.mov -af silencedetect=n=-40dB:d=0.3 -f null - 2>&1 | grep silence_end
```

Subtract the flash from the tone at both markers. In the test, sound delayed by 200 ms measured 200 ms at both, and sound that ran 0.1% slow measured 1 ms and then 59 ms.

Move sound that is 200 ms late, and sound that is 120 ms early:

```sh
ffmpeg -i late.mov -af "atrim=start=0.2,asetpts=PTS-STARTPTS" -c:v copy -c:a pcm_s16le fixed.mov
ffmpeg -i early.mov -af "adelay=120:all=1" -c:v copy -c:a pcm_s16le fixed-early.mov
```

## Look at the Picture

```sh
ffmpeg -i out.mp4 -vf "fps=12/90,scale=320:-2,tile=4x3" -frames:v 1 -update 1 sheet.png
ffmpeg -ss 5 -i out.mp4 -frames:v 12 cut_%03d.png
ffmpeg -ss 2.5 -i out.mp4 -frames:v 1 -update 1 poster.png
ffmpeg -i old.mp4 -i new.mp4 -filter_complex "[0:v]scale=-2:360[a];[1:v]scale=-2:360[b];[a][b]hstack=shortest=1" -an side.mp4
ffmpeg -i mix.wav -lavfi showwavespic=s=1600x240 -frames:v 1 -update 1 wave.png
ffmpeg -i mix.wav -lavfi showspectrumpic=s=1600x400 -frames:v 1 -update 1 spectrum.png
```

In order: one sheet of twelve frames spread over a 90 s piece, twelve frames from the fifth second, a poster, two versions side by side, the waveform, and the spectrum, where hum shows as a steady line. The first number in `fps=12/90` is the number of tiles and the second is the length of the piece in seconds. With any other pair the sheet leaves out the end or stays partly empty, and it is no longer a look at the whole piece.

## Find Faults

```sh
ffmpeg -hide_banner -nostats -i out.mp4 -vf "blackdetect=d=0.03,freezedetect=n=-60dB:d=1" -an -f null -
ffmpeg -hide_banner -nostats -i out.mp4 -vn -af silencedetect=n=-40dB:d=0.3 -f null -
ffmpeg -hide_banner -nostats -i out.mp4 -vf "select='gt(scene,0.3)',metadata=print" -an -f null - 2>&1 | grep pts_time
```

The first line reports black and frozen stretches, the second silence, and the third the times of hard cuts. `d=0.03` is short enough to find one black frame at 30 frames a second. A freeze that lasts to the end of the file prints a start and no end.

Count large changes in the brightness of the whole picture. Two changes make one flash, so more than six within one second is a failure:

```sh
ffprobe -v error -f lavfi -i "movie=out.mp4,signalstats" -show_entries frame=pts_time:frame_tags=lavfi.signalstats.YAVG -of csv=p=0 | awk -F, '
NR==1 {lo=hi=$2; next}
$2>hi {hi=$2}
$2<lo {lo=$2}
way!=1  && $2-lo>=10 {way=1;  hi=$2; t[++n]=$1}
way!=-1 && hi-$2>=10 {way=-1; lo=$2; t[++n]=$1}
END {for(i=1;i<=n;i++){c=0; for(j=i;j<=n&&t[j]-t[i]<1;j++)c++; if(c>m){m=c; at=t[i]}}
     printf "%d changes, at most %d within one second, from %.2f s\n", n, m, at}'
```

The 10 is for 8-bit video. In bright pictures it is close to the 10% change in light that WCAG counts, and in dark ones it reports more than WCAG would. Look at every passage it names, because quick cuts and fast movement show up too. It misses flashes in a small part of the picture and red flashes, so a clean result is not a proof of safety.

## Render Frames From a Page

For a page with `renderAt(t)` ([animation](animation.md)) and a browser that a script can drive. This is Node.js with Playwright, saved as `render.cjs` beside `scene.html`:

```js
const { chromium } = require('playwright');
const fs = require('fs');
const { pathToFileURL } = require('url');
const FPS = 30, SECONDS = 2;

(async () => {
  fs.mkdirSync('frames', { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  await page.goto(pathToFileURL('scene.html').href + '?render');
  await page.evaluate(() => document.fonts.ready.then(() => true));
  for (let i = 0; i < FPS * SECONDS; i++) {
    await page.evaluate((t) => window.renderAt(t), i / FPS);
    await page.screenshot({ path: `frames/f_${String(i).padStart(5, '0')}.png` });
  }
  await browser.close();
})();
```

```sh
node render.cjs
ffmpeg -framerate 30 -i frames/f_%05d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 18 -movflags +faststart scene.mp4
```

The color settings matter. Without them the pictures are converted by the rules for old standard-definition video, and players show slightly wrong colors.

A two-second loop at 30 frames a second has frames 0 to 59. Frame 60 would be frame 0 again, so it is not rendered.
