---
title: "Make a beat-synced video montage with AI"
description: "Cut video clips and photos to the beat of a song by asking Claude or Cursor. Beat detection, cuts and downbeat zooms are handled locally with FFmpeg and librosa."
---

# Make a beat-synced montage

Give your AI assistant a folder of clips and a song, and `ffmpeg-mcp-studio` cuts between them on the beat. It detects the beats and renders the video on your computer.

## Before you start

Install [FFmpeg](https://ffmpeg.org/download.html) and [uv](https://docs.astral.sh/uv/), then add the server to your client. In Claude Code:

```bash
claude mcp add ffmpeg-mcp-studio -- uvx ffmpeg-mcp-studio
```

For Claude Desktop, Cursor, Windsurf and Cline, see [Getting started](../getting-started.md#add-it-to-your-mcp-client).

## Make the montage

> *"Make a 15-second beat-synced montage of the clips in `/Users/me/trip/` to `/Users/me/song.mp3`."*

`beat_sync_montage` makes a vertical 1080 × 1920 video. Clips and photos are used in order and repeat if there aren't enough. The song is the only audio.

## Set the pace

| `cut_every_n_beats` | Feel |
| --- | --- |
| 1 | A cut on every beat, very fast |
| 2 | Every other beat (default) |
| 4 | Once per bar, calmer |

## Start at the drop

> *"Start the song at 0:42 and cut once per bar."*

## Change the look

> *"Use the cinematic colour preset, add the title 'Lisbon', make it square and turn off the zooms."*

By default there is a short zoom on the first beat of each bar.

## If the cuts feel off

- Beat detection works best on music with a clear, steady rhythm.
- Bars are counted as four beats, so zooms can land in odd places on a waltz.
- Ask for a dry run first to see the tempo and cut times without waiting for a render.

Use music you have the rights to, since platforms may mute or remove videos that use other tracks.

## Next

- [All montage options](../tools/production.md#beat_sync_montage)
- [Build your own timeline](../composition.md)
