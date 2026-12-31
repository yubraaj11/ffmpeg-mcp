---
title: "Basic FFmpeg tools: cut, crop, scale, join, GIF"
description: "MCP tools for everyday FFmpeg jobs: clip, crop, upscale, overlay, join with transitions, extract frames or audio, and make GIFs from Claude or Cursor."
---

# Basic FFmpeg tools

Single operations on one or more files. `?` marks optional parameters.

| Tool | What it does | Key parameters |
| --- | --- | --- |
| `get_video_metadata` | Probe a file for streams, codecs, duration and more | `input_video_path` |
| `extract_frames` | Save frames as images (evenly spaced, by interval, or one per second) | `input_video_path`, `number_of_frames?`, `timestamp_offset?` |
| `extract_audio` | Pull the audio track out to a `.wav` file | `input_video_path` |
| `scale_video` | Upscale to `1080p`, `2k` or `4k`, keeping the aspect ratio | `input_video_path`, `resolution="1080p"` |
| `crop_video` | Crop to a region | `input_video_path`, `width`, `height`, `x_offset`, `y_offset`, `safe_crop` |
| `clip_video` | Cut a sub-clip by start time and duration | `input_video_path`, `start_timestamp`, `duration` |
| `lossless_cut` | Keep several parts of a video and join them without re-encoding; keeps MKV, all tracks and chapters. Cuts start on keyframes | `input_video_path`, `segments: [{start, end}]`, `output_filename?` |
| `make_gif` | Turn a segment into an optimized GIF | `input_video_path`, `start_timestamp`, `duration` |
| `overlay_image` | Composite an image (logo, watermark) with timing and opacity | `input_video_path`, `overlay_image_path`, `positioning`, `opacity`, `start_time`, `duration` |
| `overlays_video` | Overlay a looping video onto another | `input_video_path`, `overlay_video_path`, `positioning`, `scale` |
| `trim_and_concat_operation` | Trim several clips and join them | `inputs: [{path, start_time?, end_time?}]`, `width`, `height` |
| `get_normalized_clips` | Bring clips to a common resolution, frame rate and codec, in parallel | `input_video_clips`, `resolution`, `frame_rate`, `crf` |
| `concat_clips_with_transition` | Join clips with an `xfade` transition | `input_video_clips`, `transition_type="fade"`, `transition_duration` |

## Transitions

`concat_clips_with_transition` and the [composition](../composition.md) renderer accept any FFmpeg `xfade` transition: `fade`, `dissolve`, `wipeleft`, `wiperight`, `slideup`, `slidedown`, `circleopen`, `circlecrop`, `pixelize`, `radial`, `zoomin` and [many more](https://trac.ffmpeg.org/wiki/Xfade).

## Example prompts

> *"What codec and frame rate is `/videos/raw.mov`?"*
>
> *"Cut 00:01:05 to 00:01:20 out of `/videos/talk.mp4` and scale it to 1080p."*
>
> *"Put `/brand/logo.png` in the bottom-right of `/videos/promo.mp4` at 80% opacity."*
