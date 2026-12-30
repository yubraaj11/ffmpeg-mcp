---
title: "JSON video timeline reference"
description: "Every field of the render_composition timeline: clips, speed ramps, zooms, transitions, captions, text overlays, music and platform export, rendered with FFmpeg."
---

# Composition reference

`render_composition` takes one JSON object describing the whole edit and renders it in stages:

1. **Per clip:** trim → speed → reframe → zoom → colour
2. **Join:** clips are joined with transitions
3. **Finish:** captions, titles, logos, music, then platform export

Pass `dry_run=true` to get the resolved timeline back without rendering.

## Example

```json
{
  "format": "reel",
  "clips": [
    {"path": "/videos/hook.mp4", "end": 4, "zoom": [{"start": 1.5, "end": 4, "zoom": 1.2, "ease": "snap"}]},
    {"path": "/videos/broll.mp4", "start": 2, "end": 6, "speed_ramp": [{"start": 1, "end": 3, "speed": 0.4}], "color": "cinematic"},
    {"path": "/photos/product.jpg", "image_duration": 2.5, "transition_in": {"type": "slideup", "duration": 0.3}}
  ],
  "default_transition": {"type": "fade", "duration": 0.4},
  "text_overlays": [{"text": "3 editing tricks", "start": 0, "duration": 2.5, "style": "title", "animation": "slide_up"}],
  "image_overlays": [{"path": "/brand/logo.png", "position": "top_right", "width": 160, "opacity": 0.9}],
  "captions": {"style": "karaoke", "mode": "phrase_highlight"},
  "music": {"path": "/music/track.mp3", "volume": 0.25, "duck": true},
  "export": {"platform": "instagram_reel"}
}
```

!!! info "Which clock is a time on?"
    - Clip `start`/`end` and `speed_ramp` times are **seconds in the source file**.
    - `zoom` times are **seconds within the clip's output**, after trimming and speed changes.
    - Text and image overlay times are **seconds on the final timeline**.

## Composition

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| `format` | string | `reel` | `reel`, `story`, `shorts`, `tiktok`, `square`, `portrait`, `landscape` |
| `fps` | int | `30` | 12 to 60 |
| `reframe_mode` | string | `crop` | `crop`, `blur_fill`, `pad` |
| `clips` | [Clip](#clip)[] | required | At least one |
| `default_transition` | [Transition](#transition) | `null` | Between every pair of clips; `null` means hard cuts |
| `text_overlays` | [TextOverlay](#textoverlay)[] | `[]` | |
| `image_overlays` | [ImageOverlay](#imageoverlay)[] | `[]` | |
| `captions` | [Captions](#captions) | `null` | |
| `music` | [Music](#music) | `null` | |
| `color` | string | `null` | Grade for every clip that has no `color` of its own |
| `export` | [Export](#export) | defaults | |

## Clip

Images (`.jpg`, `.png`, `.webp`, `.bmp`, `.tif`) become still clips with a gentle ken-burns zoom.

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| `path` | string | required | Video or image |
| `start` | float | `0` | Trim start in the source |
| `end` | float | `null` | Trim end in the source; `null` means end of file |
| `image_duration` | float | `3.0` | Length of an image clip |
| `speed` | float | `1.0` | 0.1 to 10 |
| `speed_ramp` | [SpeedSegment](#speedsegment)[] | `null` | |
| `zoom` | [ZoomSegment](#zoomsegment)[] | `null` | |
| `ken_burns` | float | `null` | Slow zoom reaching this factor at the clip end, 1.0 to 2.0 |
| `color` | string | `null` | Colour preset |
| `volume` | float | `1.0` | 0 to 4 |
| `mute` | bool | `false` | |
| `reframe_mode` | string | `null` | Overrides the composition's `reframe_mode` |
| `focus_x`, `focus_y` | float | `0.5` | Crop focus as a fraction of width and height |
| `transition_in` | [Transition](#transition) | `null` | From the previous clip; overrides `default_transition` |

### SpeedSegment

Times are seconds from the clip's trimmed start, before speed changes. Give either `speed`, or both `speed_start` and `speed_end` for a gradual ramp.

| Field | Type | Notes |
| --- | --- | --- |
| `start`, `end` | float | Segment bounds |
| `speed` | float | Constant speed, e.g. `0.5` for slow motion |
| `speed_start`, `speed_end` | float | Ramp from one speed to the other |

### ZoomSegment

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| `start`, `end` | float | required | Seconds in the clip's output |
| `zoom` | float | `1.2` | 1.0 to 4.0 |
| `center_x`, `center_y` | float | `0.5` | Focus point as a fraction of the frame |
| `ease` | string | `smooth` | `smooth` or `snap` |
| `ramp` | float | `0.3` | Ease-in/out seconds when `ease` is `smooth` |

## Transition

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| `type` | string | `fade` | Any `xfade` name, or `none` for a hard cut |
| `duration` | float | `0.4` | Up to 3 seconds |

## TextOverlay

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| `text` | string | required | |
| `start` | float | `0` | Seconds on the final timeline |
| `duration` | float | `3.0` | |
| `style` | string | `title` | `bold_pop`, `karaoke`, `classic`, `minimal`, `boxed`, `title`, `subtitle` |
| `position` | string | `top_center` | Named position, or set `x` and `y` |
| `x`, `y` | float | `null` | Explicit centre as a fraction of the frame; give both |
| `animation` | string | `fade` | `none`, `fade`, `slide_up`, `slide_down` |
| `color` | string | `null` | Override, e.g. `#FFE600` |
| `size` | float | `null` | Font size as a fraction of video height, up to 0.3 |

## ImageOverlay

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| `path` | string | required | |
| `start` | float | `0` | |
| `duration` | float | `null` | `null` means until the end |
| `position` | string | `top_right` | Or set `x` and `y` |
| `width` | int | `200` | Pixels, aspect kept; `null` keeps the original size |
| `opacity` | float | `1.0` | |
| `animation` | string | `fade` | |

## Captions

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| `enabled` | bool | `true` | |
| `style` | string | `bold_pop` | |
| `mode` | string | `phrase_highlight` | `phrase_highlight`, `word`, `phrase` |
| `words_per_line` | int | `3` | 1 to 8 |
| `position` | string | `caption` | |
| `transcript_path` | string | `null` | A `.json` from `transcribe_audio`, or an `.srt`, instead of auto-transcribing |
| `engine` | string | `auto` | `auto`, `tinyasr`, `whisper`; see [engines](getting-started.md#speech-to-text-engines) |
| `model_size` | string | `null` | Whisper only: `tiny`, `base`, `small`, `medium`, `large-v3` |
| `language` | string | `null` | ISO code such as `en`; `null` auto-detects |

## Music

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| `path` | string | required | |
| `volume` | float | `0.25` | 0 to 2 |
| `duck` | bool | `true` | Lower the music while someone speaks |
| `fade_in` | float | `0.5` | Seconds |
| `fade_out` | float | `1.5` | Seconds |
| `start_offset` | float | `0` | Start the song this many seconds in |

## Export

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| `platform` | string | `instagram_reel` | See [platforms](tools/creator.md#platforms) |
| `crf` | int | `20` | 14 to 32, lower is higher quality |
| `preset` | string | `medium` | x264 preset, `ultrafast` to `slow` |
| `normalize_loudness` | bool | `true` | |
| `target_lufs` | float | `-14` | −30 to −8 |
