---
title: "Add captions to a video with Claude"
description: "Add animated, word-synced captions to a video by asking Claude or Cursor. Speech is transcribed on your computer, with no upload, and you can fix misheard words."
---

# Add captions to a video with Claude

Ask your AI assistant for captions, and `ffmpeg-mcp-studio` transcribes the speech, times each word and burns the captions into the video. It all happens on your computer, so the video is never uploaded.

## Before you start

Install [FFmpeg](https://ffmpeg.org/download.html) and [uv](https://docs.astral.sh/uv/), then add the server to your client. In Claude Code:

```bash
claude mcp add ffmpeg-mcp-studio -- uvx ffmpeg-mcp-studio
```

For Claude Desktop, Cursor, Windsurf and Cline, see [Getting started](../getting-started.md#add-it-to-your-mcp-client).

## Ask for captions

> *"Add karaoke captions to `/Users/me/talk.mp4`."*

The assistant calls `add_captions` and returns the path of the captioned video. The first run downloads a speech model of about 30–40 MB.

## Choose how they look

| You want | Ask for |
| --- | --- |
| Uppercase text with the spoken word in yellow | `bold_pop` style (default) |
| A highlight pill behind the spoken word | `karaoke` style |
| Boxed subtitles | `classic` style |
| One word at a time | `word` mode |
| Plain phrases with no highlight | `phrase` mode |

You can also set how many words appear at once and where they sit:

> *"Caption `/Users/me/talk.mp4` in the bold_pop style, one word at a time, in the centre."*

## Fix misheard words

The transcript is saved as a `.json` file in the `transcripts/` output folder. Correct the words, then ask:

> *"Caption `/Users/me/talk.mp4` again using the transcript at `/Users/me/ffmpeg-mcp-output/transcripts/captions_transcript.json`."*

Use the path the assistant gave you. Nothing is transcribed a second time.

## Get an SRT file instead

> *"Transcribe `/Users/me/talk.mp4` and give me the SRT."*

`transcribe_audio` writes an `.srt` and a word-timed `.json` without changing the video. If you already have an `.srt`, pass it to `add_captions` and it will use that.

## Other languages

The language is detected automatically. For short or noisy clips, naming it is more reliable: *"the video is in Spanish"*. If yours isn't supported by the default engine, [install Whisper as well](../getting-started.md#speech-to-text-engines).

## Next

- [Turn it into a vertical Reel or Short](landscape-to-vertical-video.md)
- [All caption options](../tools/creator.md#captions-and-text)
