---
title: "AI video editor MCP server for Claude and Cursor"
description: "Free, open-source MCP server that lets Claude, Cursor and other AI assistants edit video with FFmpeg: captions, Reels, Shorts, jump cuts and montages, all run locally."
hide:
  - toc
---

# AI video editor for Claude, Cursor and any MCP client

<div class="fm-home" markdown>

```bash
uvx ffmpeg-mcp-studio
```

[Get started](getting-started.md){ .md-button .md-button--primary }
[Tools](tools/index.md){ .md-button }
[PyPI](https://pypi.org/project/ffmpeg-mcp-studio/){ .md-button }
[GitHub](https://github.com/yubraaj11/ffmpeg-mcp){ .md-button }

</div>

The project is **ffmpeg-mcp**; the package on PyPI is **[`ffmpeg-mcp-studio`](https://pypi.org/project/ffmpeg-mcp-studio/)**.

`ffmpeg-mcp` is a [Model Context Protocol (MCP)](https://modelcontextprotocol.io) server that turns **FFmpeg** into a video editing toolkit your LLM can drive.

- **Captions, locally.** Word-synced karaoke captions and `.srt` subtitles, transcribed on your machine with TinyASR or [optional Whisper](getting-started.md#speech-to-text-engines).
- **Reels, Shorts, TikTok.** Reframe to 9:16, 1:1 or 4:5 and export upload-ready files at −14 LUFS.
- **Beat-synced edits.** Cut on the beat, with pulse zooms on downbeats and music that ducks under speech.
- **One-call production.** A JSON timeline, or a single preset call, turns raw clips into a finished MP4.
- **Everyday FFmpeg.** Clip, crop, scale, overlay, join with transitions, extract frames and audio, make GIFs.
- **Private.** Every render and transcription runs locally. Your videos are never uploaded.

## How it works

You describe the edit in plain English:

> *"Grab the first 10 seconds of `demo.mov`, scale it to 1080p, put my logo in the top-right corner, and turn it into a GIF."*

The model picks the right tools and calls them in order. Each tool is a small, validated Python function that builds an FFmpeg command, runs it, and returns the output path or a structured error the model can read and recover from.

## What's in the box

| Group | Tools | Use it for |
| --- | --- | --- |
| [Basic FFmpeg tools](tools/basic.md) | 12 | Probing, clipping, cropping, scaling, overlays, concatenation, GIFs, frames and audio |
| [Creator editing tools](tools/creator.md) | 12 | Reframing, captions, titles, zooms, speed ramps, colour, music, beats, jump cuts, platform export |
| [Full video production](tools/production.md) | 5 | A declarative timeline renderer and one-call presets for Reels, montages and talking-head videos |

## Guides

- [Add captions to a video](guides/add-captions-to-video.md)
- [Turn a landscape video into a Reel, Short or TikTok](guides/landscape-to-vertical-video.md)
- [Remove silences and make jump cuts](guides/remove-silence-from-video.md)
- [Make a beat-synced montage](guides/beat-synced-montage.md)
- [Edit a talking-head video](guides/edit-talking-head-video.md)

## Use cases

- **Talking-head Reels and Shorts**: vertical crop, karaoke captions, punch-in zooms and jump cuts from one recording.
- **Beat-synced montages**: travel, event and product clips cut on the beat of your song.
- **Podcast and interview clips**: transcribe, cut highlights, burn in subtitles and export for every platform.
- **Product promos and ads**: titles, logo watermark, colour look, music and transitions in one timeline.
- **Repurposing**: turn landscape footage into 9:16 with a blurred-background fill.

## Where to find it

| Where | What it is |
| --- | --- |
| [PyPI: `ffmpeg-mcp-studio`](https://pypi.org/project/ffmpeg-mcp-studio/) | The package that `uvx ffmpeg-mcp-studio` and `pip install ffmpeg-mcp-studio` install |
| [Official MCP Registry](https://registry.modelcontextprotocol.io/v0/servers?search=ffmpeg-mcp) | Listed as `io.github.yubraaj11/ffmpeg-mcp` |
| [mcprush](https://mcprush.com/to/ffmpeg-mcp-studio?ref=badge) | Directory listing |
| [GitHub](https://github.com/yubraaj11/ffmpeg-mcp) | Source code, issues and releases |
