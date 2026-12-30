---
title: "Remove silence from a video and make jump cuts"
description: "Cut pauses and dead air out of a video automatically with Claude and FFmpeg. Set the noise level, shortest pause and padding for clean jump cuts, all on your computer."
---

# Remove silence from a video automatically

Cut the pauses out of a talking video by asking your AI assistant. `ffmpeg-mcp-studio` finds the quiet parts, removes them and joins the rest into tight jump cuts, on your computer.

## Before you start

Install [FFmpeg](https://ffmpeg.org/download.html) and [uv](https://docs.astral.sh/uv/), then add the server to your client. In Claude Code:

```bash
claude mcp add ffmpeg-mcp-studio -- uvx ffmpeg-mcp-studio
```

For Claude Desktop, Cursor, Windsurf and Cline, see [Getting started](../getting-started.md#add-it-to-your-mcp-client).

## Cut the pauses

> *"Remove the silences from `/Users/me/talk.mp4`."*

`remove_silences` returns the new video, the length before and after, and the parts it kept.

## Adjust the cuts

| Problem | Setting | Try |
| --- | --- | --- |
| Pauses stay in because the room is noisy | `noise_db` (default −35) | −30, then −25 |
| Quiet speech gets cut | `noise_db` | −40 |
| Too many cuts | `min_silence` (default 0.5 s) | 0.8 |
| Words sound clipped at the edges | `padding` (default 0.12 s) | 0.2 |

You can describe the problem instead of naming the setting:

> *"The cuts are too tight. Leave a little more room around each sentence."*

## What it can't do

It works on volume, not on words. It removes quiet gaps, but not "um", repeated sentences or background music playing under a pause.

## Do it all in one go

For a vertical video with jump cuts, zooms and captions together, see [Edit a talking-head video](edit-talking-head-video.md).
