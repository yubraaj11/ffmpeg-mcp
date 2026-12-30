---
title: "All 29 video editing tools"
description: "The 29 tools in the ffmpeg-mcp-studio server: basic FFmpeg operations, creator edits such as captions and jump cuts, and one-call video production."
---

# Tools overview

The server exposes 29 tools in three groups. You don't call them yourself: your MCP client's model reads their descriptions and picks the right ones for your request.

| Group | When the model uses it |
| --- | --- |
| [Basic FFmpeg tools](basic.md) | Single operations: probe, cut, crop, scale, overlay, join, extract |
| [Creator editing tools](creator.md) | One effect on one file: reframe, captions, titles, zoom, speed, colour, music, jump cuts, export |
| [Full video production](production.md) | A finished video from several clips, through a timeline or a one-call preset |

## Choosing a path

- **One finished Reel, Short or TikTok:** `make_reel_from_clips`, `beat_sync_montage` or `talking_head_reel`.
- **Full control over the edit:** `render_composition` with a JSON timeline. See the [composition reference](../composition.md).
- **One change to an existing file:** the single-effect creator tools.

## Results and errors

Every tool returns either the output file path or a JSON error:

```json
{
  "status": "ERROR",
  "error_type": "FileNotFoundError",
  "message": "Input file does not exist: /videos/missing.mp4",
  "time": "2026-01-01T12:00:00.000000+00:00"
}
```

Input paths are checked for existence, emptiness and validity before FFmpeg runs, so most mistakes come back as a readable message the model can fix.

Use `render_preview` to get a contact sheet of thumbnails and check an edit visually.
