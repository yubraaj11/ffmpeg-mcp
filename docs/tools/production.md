---
title: "Make Reels, montages and talking-head videos"
description: "One-call MCP tools that turn raw clips into a finished Reel, beat-synced montage or captioned talking-head video, rendered locally with FFmpeg."
---

# Full video production

These tools produce a finished video from several inputs. The three presets build a [composition](../composition.md) for you and render it. All of them accept `dry_run=true`, which returns the resolved timeline without rendering, so the model can check timing first.

| Tool | What it does |
| --- | --- |
| `get_editing_capabilities` | Lists every format, platform, style, colour preset, transition and position the tools accept |
| `render_composition` | Renders a whole edit from a JSON timeline. See the [composition reference](../composition.md) |
| `make_reel_from_clips` | Videos and photos → a captioned, titled, transitioned Reel with music |
| `beat_sync_montage` | Cuts between clips on the song's beats, with pulse zooms on downbeats |
| `talking_head_reel` | A talking-to-camera recording → vertical crop, karaoke captions, punch-ins, optional jump cuts, ducked music |

## `make_reel_from_clips`

| Parameter | Default | Notes |
| --- | --- | --- |
| `clips` | required | Video and image paths, in order |
| `music_path` | `None` | Background track |
| `title` | `None` | Title shown at the start |
| `captions` | `true` | Auto-transcribe and burn in captions |
| `caption_style` | `bold_pop` | Any text style |
| `transition` | `fade` | Any `xfade` name, or `None` for hard cuts |
| `transition_duration` | `0.4` | Seconds |
| `color` | `None` | Colour preset |
| `target_duration` | `None` | Trim the result to this length |
| `format` | `reel` | Output format |
| `reframe_mode` | `crop` | `crop`, `blur_fill` or `pad` |

> *"Make a Reel from these 6 clips with the title 'Lisbon in 30 seconds', a warm look, and `song.mp3`."*

## `beat_sync_montage`

| Parameter | Default | Notes |
| --- | --- | --- |
| `clips` | required | Source clips, used in order and cycled if needed |
| `music_path` | required | The song to cut to |
| `cut_every_n_beats` | `2` | Cut length in beats |
| `target_duration` | `15.0` | Seconds |
| `music_start_offset` | `0.0` | Start the song here, for example at the drop |
| `zoom_on_downbeats` | `true` | Pulse zoom on each downbeat |
| `transition` | `None` | Hard cuts by default |
| `color`, `title`, `format` | | As above |

> *"Make a 15-second beat-synced montage of everything in `~/trip/` to `song.mp3`, starting at 0:42."*

## `talking_head_reel`

| Parameter | Default | Notes |
| --- | --- | --- |
| `video_path` | required | The recording |
| `caption_style` | `karaoke` | Any text style |
| `caption_mode` | `phrase_highlight` | `phrase_highlight`, `word` or `phrase` |
| `remove_silence` | `false` | Jump-cut out pauses |
| `auto_punch_in_every` | `4.0` | Seconds between punch-ins; `None` turns them off |
| `punch_in_zoom` | `1.15` | Zoom factor |
| `music_path` | `None` | Background track, ducked under speech |
| `music_volume` | `0.12` | |
| `focus_x` | `0.5` | Horizontal crop position, 0 = left, 1 = right |
| `title`, `color`, `format` | | As above |

> *"Turn `talk.mov` into a Reel with karaoke captions, cut out the pauses, and put `lofi.mp3` quietly underneath."*
