---
title: "Cut and join video without re-encoding"
description: "Cut parts out of a video and join the rest with no quality loss, by asking Claude or Cursor. Keeps MKV, every audio track, subtitles and chapters. Runs locally."
---

# Cut and join video without re-encoding

Keep the parts you want and join them into one file with no quality loss. `ffmpeg-mcp-studio` copies the original video and audio instead of encoding them again, so even long recordings finish quickly.

## Before you start

Install [FFmpeg](https://ffmpeg.org/download.html) and [uv](https://docs.astral.sh/uv/), then add the server to your client. In Claude Code:

```bash
claude mcp add ffmpeg-mcp-studio -- uvx ffmpeg-mcp-studio
```

For Claude Desktop, Cursor, Windsurf and Cline, see [Getting started](../getting-started.md#add-it-to-your-mcp-client).

## Make the cut

> *"Losslessly keep 0:10–1:30, 2:05–4:00 and 7:12–9:45 of `/Users/me/recording.mkv` and join them."*

`lossless_cut` writes one new file and leaves the original alone. It keeps:

- The container, so an MKV stays an MKV
- The resolution, frame rate and codecs
- Every audio and subtitle track, with names and languages
- Chapters, moved to their new times
- Attachments in MKV files, such as subtitle fonts

## Why cuts can start a little early

A copied video can only begin on a keyframe, a frame stored in full. Each part therefore starts at the keyframe at or before the time you asked for, so nothing you wanted is lost. The result lists the real start of every part. Parts can also end a few frames late.

If the piece you are cutting out has no keyframe in it, that piece stays in, and the result marks the part as `merged_with_previous`.

### Get closer cuts from OBS

Keyframe spacing is set when you record. In OBS, open **Settings → Output**, switch the output mode to **Advanced**, and set the recording encoder's **Keyframe Interval** to 1 or 2 seconds. Files get a little larger, and cuts land closer to where you want them.

## When to use something else

Use [`render_composition`](../composition.md) when you need frame-exact cuts, transitions, captions or a different size. Those need re-encoding.

Check the result before you delete the original.
