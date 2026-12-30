---
title: "Edit a talking-head video into a Reel with AI"
description: "Turn one talking-to-camera recording into a vertical Reel or Short with captions, jump cuts, punch-in zooms and quiet music, using Claude and FFmpeg on your computer."
---

# Edit a talking-head video into a Reel or Short

Turn one recording of yourself talking to camera into a finished vertical video with a single request. `ffmpeg-mcp-studio` crops it, adds captions and zooms, and can cut the pauses and add music.

## Before you start

Install [FFmpeg](https://ffmpeg.org/download.html) and [uv](https://docs.astral.sh/uv/), then add the server to your client. In Claude Code:

```bash
claude mcp add ffmpeg-mcp-studio -- uvx ffmpeg-mcp-studio
```

For Claude Desktop, Cursor, Windsurf and Cline, see [Getting started](../getting-started.md#add-it-to-your-mcp-client).

## Make the Reel

> *"Turn `/Users/me/talk.mov` into a Reel with karaoke captions, cut out the pauses, and put `/Users/me/lofi.mp3` quietly underneath."*

`talking_head_reel` does all of this in one render:

1. Cuts the pauses, if you ask for it
2. Crops to 1080 × 1920
3. Adds punch-in zooms, on alternate cuts or every few seconds
4. Transcribes the speech and burns in word-synced captions
5. Lowers the music while you speak

## Common changes

| You want | Say |
| --- | --- |
| A hook at the start | *"Add the title '3 editing mistakes'"* |
| No zooms | *"Turn off the punch-ins"* |
| You're not in the middle of the shot | *"I'm on the left of the frame"* |
| A different look | *"Use the warm colour preset"* |

## Fix a caption

The result includes a transcript path. Correct the words in that file, then ask the assistant to render the same edit again with the corrected transcript. It does this through [`render_composition`](../composition.md#captions).

## Before a long render

> *"Do a dry run first and show me the timeline."*

Rendering can take a minute or more. If your client gives up too early, [raise its tool timeout](../getting-started.md#add-it-to-your-mcp-client).

## Next

- [All talking-head options](../tools/production.md#talking_head_reel)
- [Caption styles](add-captions-to-video.md#choose-how-they-look)
