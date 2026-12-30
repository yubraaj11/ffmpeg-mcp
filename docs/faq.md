---
title: "FAQ: AI video editing with Claude and FFmpeg"
description: "Answers about ffmpeg-mcp-studio: privacy, supported MCP clients, captions, Reels and Shorts, TinyASR or Whisper, timeouts and where output files go."
---

# FAQ

## How do I add captions or subtitles with Claude?

Install the server, then ask: *"Add karaoke captions to `/path/talk.mp4`"*. It transcribes locally with TinyASR or Whisper (`add_captions`) and burns in word-synced captions. Use `transcribe_audio` if you only want an `.srt` file.

## Should I use TinyASR or Whisper?

Start with TinyASR: it is included and has a small download. Add Whisper if you need a language TinyASR lacks, or want a larger model such as `large-v3`. See [Speech-to-text engines](getting-started.md#speech-to-text-engines).

## Can it make Instagram Reels, YouTube Shorts or TikToks?

Yes. `make_reel_from_clips`, `talking_head_reel` and `beat_sync_montage` output 1080×1920 videos, and `export_for_platform` produces upload-ready files (H.264/AAC, fast-start, −14 LUFS) for `instagram_reel`, `tiktok`, `youtube_shorts` and more.

## Does it upload my videos anywhere?

No. Everything, speech-to-text included, runs locally with FFmpeg. The speech model is downloaded once from Hugging Face.

## Which MCP clients does it work with?

Any client that supports stdio MCP servers: Claude Desktop, Claude Code, Cursor, Windsurf, Cline, Continue, Zed and others.

## Do I need FFmpeg installed?

Yes. Install `ffmpeg` (it includes `ffprobe`) and make sure it is on your `PATH`: `brew install ffmpeg`, `apt install ffmpeg`, or `winget install ffmpeg`.

## A render timed out in my client

Captions and full compositions can take a minute or more, and the first caption run also downloads the speech model. Raise the client's tool timeout, for example `"timeout": 600` in Cline.

## Where are my files?

See [Where outputs go](getting-started.md#where-outputs-go). Set `FFMPEG_MCP_OUTPUT_DIR` to choose the folder.

## Is it an alternative to CapCut or Instagram Edits?

It covers many of the same creator features (captions, beat sync, speed ramps, zooms, transitions, music), driven by your AI assistant and scriptable through a JSON timeline instead of a GUI.
