---
title: "Convert landscape video to 9:16 for Reels, Shorts and TikTok"
description: "Turn a 16:9 video into a vertical 9:16 Reel, YouTube Short or TikTok with Claude and FFmpeg. Crop, blurred background or padding, exported ready to upload."
---

# Convert a landscape video to vertical for Reels, Shorts and TikTok

Turn a 16:9 recording into a 1080 × 1920 video by asking your AI assistant. `ffmpeg-mcp-studio` reframes and exports it with FFmpeg on your computer.

## Before you start

Install [FFmpeg](https://ffmpeg.org/download.html) and [uv](https://docs.astral.sh/uv/), then add the server to your client. In Claude Code:

```bash
claude mcp add ffmpeg-mcp-studio -- uvx ffmpeg-mcp-studio
```

For Claude Desktop, Cursor, Windsurf and Cline, see [Getting started](../getting-started.md#add-it-to-your-mcp-client).

## Convert and export in one step

> *"Export `/Users/me/interview.mp4` for YouTube Shorts."*

`export_for_platform` resizes the video, sets the loudness to −14 LUFS and writes an H.264/AAC MP4 ready to upload. It warns you if the video is longer than the limit it has for that platform.

| Platform | Size | Length limit used |
| --- | --- | --- |
| Instagram Reels | 1080 × 1920 | 180 s |
| Instagram Stories | 1080 × 1920 | 60 s |
| TikTok | 1080 × 1920 | 600 s |
| YouTube Shorts | 1080 × 1920 | 180 s |

Platforms change their limits, so check the current one if you are close to it.

## Choose how the picture fits

| Mode | Result | Good for |
| --- | --- | --- |
| `blur_fill` | The whole picture over a blurred copy of itself | Wide shots, screen recordings |
| `crop` | Fills the frame and cuts off the sides | One person or subject |
| `pad` | The whole picture with black bars | When nothing may be cropped or blurred |

`export_for_platform` uses `blur_fill` unless you ask for something else.

## Keep an off-centre subject in frame

Cropping keeps the middle by default. If the subject is to one side, say so:

> *"Reframe `/Users/me/interview.mp4` to 9:16 with a crop. The speaker is on the right third of the frame."*

The assistant sets `focus_x`, where 0 is the left edge and 1 is the right. The crop stays in one place and does not follow a moving subject.

## Check it before you post

> *"Show me a preview of the result."*

`render_preview` makes a contact sheet of frames, so you can see whether anything was cut off.

## Next

- [Add captions](add-captions-to-video.md)
- [Formats and platforms](../tools/creator.md#formats)
