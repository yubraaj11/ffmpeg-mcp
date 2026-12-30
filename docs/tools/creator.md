---
title: "Caption, reframe, zoom and jump-cut tools"
description: "MCP tools for creator edits: animated captions, 9:16 reframing, titles, zooms, speed ramps, colour looks, ducked music, jump cuts and platform export."
---

# Creator editing tools

Each tool applies one effect to one file. They share their filter code with the [composition renderer](../composition.md), so an effect looks the same either way.

| Tool | What it does | Key parameters |
| --- | --- | --- |
| `reframe_video` | Convert to 9:16, 1:1, 4:5 or 16:9 | `target_format`, `mode` (`crop` / `blur_fill` / `pad`), `focus_x?`, `focus_y?` |
| `add_text_overlay` | Styled, auto-wrapped title or label with an animation | `text`, `start_time`, `duration?`, `style`, `position`, `animation` |
| `transcribe_audio` | Local speech-to-text with word timestamps, saved as `.json` and `.srt` | `input_media_path`, `engine="auto"`, `model_size?`, `language?` |
| `add_captions` | Burned-in, word-synced captions | `style`, `mode`, `words_per_line`, `position`, `transcript_path?`, `engine="auto"`, `model_size?`, `language?` |
| `change_speed` | Constant speed, slow-motion segments or gradual ramps, pitch preserved | `speed?` or `speed_ramp: [{start, end, speed \| speed_start + speed_end}]` |
| `apply_zoom` | Punch-in zooms and a ken-burns push | `zooms: [{start, end, zoom, center_x, center_y, ease}]`, `ken_burns?` |
| `apply_color_filter` | A colour look or a `.cube` LUT | `preset?`, `lut_path?`, `intensity` |
| `add_background_music` | Music bed that loops or trims, fades, and ducks under speech | `music_path`, `volume`, `duck_voice`, `start_offset`, `replace_audio` |
| `detect_beats` | Tempo, beat and downbeat times of a song | `audio_path`, `start_offset?`, `max_duration?` |
| `remove_silences` | Jump-cut out pauses and dead air | `noise_db=-35`, `min_silence=0.5`, `padding=0.12` |
| `export_for_platform` | Upload-ready file: right size, H.264/AAC, fast-start, −14 LUFS | `platform`, `reframe_mode="blur_fill"`, `crf`, `normalize_loudness` |
| `render_preview` | Contact sheet of timestamped thumbnails to check an edit | `number_of_frames=8`, `columns`, `timestamps?` |

## Formats

| Format | Size |
| --- | --- |
| `reel`, `story`, `shorts`, `tiktok` | 1080 × 1920 |
| `square` | 1080 × 1080 |
| `portrait` | 1080 × 1350 |
| `landscape` | 1920 × 1080 |

Reframe modes: `crop` fills the frame and cuts the edges (move the window with `focus_x`/`focus_y`), `blur_fill` puts the full frame over a blurred copy of itself, and `pad` adds bars.

## Platforms

| Platform | Format | Max length | Video bitrate |
| --- | --- | --- | --- |
| `instagram_reel` | reel | 180 s | 8M |
| `instagram_story` | story | 60 s | 8M |
| `instagram_feed` | portrait | 3600 s | 8M |
| `tiktok` | tiktok | 600 s | 8M |
| `youtube_shorts` | shorts | 180 s | 10M |
| `youtube` | landscape | none | 12M |

All exports are 30 fps, H.264/AAC with fast-start, and loudness-normalized to −14 LUFS by default.

## Captions and text

Text styles: `bold_pop`, `karaoke`, `classic`, `minimal`, `boxed`, `title`, `subtitle`.

Caption modes:

- `phrase_highlight`: shows a few words at a time and highlights the one being spoken
- `word`: one word at a time
- `phrase`: plain phrases, no highlight

Positions: `top_left`, `top_center`, `top_right`, `center_left`, `center`, `center_right`, `bottom_left`, `bottom_center`, `bottom_right`, `caption`.

Animations: `none`, `fade`, `slide_up`, `slide_down`.

!!! tip "Fixing misheard words"
    `add_captions` saves its transcript to `transcripts/` in the output folder. Correct the words in the `.json`, then pass it back as `transcript_path` to re-render without transcribing again.

Speech is transcribed with TinyASR by default, or Whisper if you install it. See [Speech-to-text engines](../getting-started.md#speech-to-text-engines).

Text and captions are drawn with Pillow using the bundled Montserrat font, so they work on FFmpeg builds without `libass` or `freetype`.

## Colour presets

`warm`, `cool`, `vintage`, `bw`, `vivid`, `cinematic`, `matte`, `moody`. Pass `lut_path` to use your own `.cube` LUT instead, and `intensity` to blend it with the original.
