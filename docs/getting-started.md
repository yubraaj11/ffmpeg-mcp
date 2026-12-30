---
title: "Install the FFmpeg MCP server in Claude, Cursor or Cline"
description: "Set up ffmpeg-mcp-studio in Claude Desktop, Claude Code, Cursor, Windsurf or Cline with one uvx command, then edit videos by asking. Runs on macOS, Linux and Windows."
---

# Getting started

## Requirements

- **Python 3.12+**
- **[FFmpeg](https://ffmpeg.org/download.html)** on your `PATH` (it provides `ffmpeg` and `ffprobe`)
- **[uv](https://docs.astral.sh/uv/)**

=== "macOS"

    ```bash
    brew install ffmpeg uv
    ```

=== "Debian / Ubuntu"

    ```bash
    sudo apt install ffmpeg
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

=== "Windows"

    ```powershell
    winget install ffmpeg
    winget install astral-sh.uv
    ```

Check that FFmpeg is found:

```bash
ffmpeg -version
```

## Install

The package is published on PyPI as **[`ffmpeg-mcp-studio`](https://pypi.org/project/ffmpeg-mcp-studio/)**. It installs two commands, `ffmpeg-mcp-studio` and `ffmpeg-mcp`, which run the same server.

[![PyPI](https://img.shields.io/pypi/v/ffmpeg-mcp-studio.svg)](https://pypi.org/project/ffmpeg-mcp-studio/)
[![Python](https://img.shields.io/pypi/pyversions/ffmpeg-mcp-studio.svg)](https://pypi.org/project/ffmpeg-mcp-studio/)

### With `uvx` (recommended)

No clone needed. [`uvx`](https://docs.astral.sh/uv/guides/tools/) downloads the package from PyPI and runs it in an isolated environment:

```bash
uvx ffmpeg-mcp-studio
```

Or install it with pip:

```bash
pip install ffmpeg-mcp-studio
ffmpeg-mcp-studio
```

To upgrade later, run `uvx ffmpeg-mcp-studio@latest` once (or `pip install -U ffmpeg-mcp-studio`). To run unreleased code from GitHub:

```bash
uvx --from git+https://github.com/yubraaj11/ffmpeg-mcp-studio ffmpeg-mcp-studio
```

### From source

```bash
git clone https://github.com/yubraaj11/ffmpeg-mcp-studio.git
cd ffmpeg-mcp-studio
uv sync --frozen
```

## Add it to your MCP client

=== "Claude Desktop / Cursor / Windsurf"

    ```json
    {
      "mcpServers": {
        "ffmpeg-mcp-studio": {
          "command": "uvx",
          "args": ["ffmpeg-mcp-studio"],
          "env": { "FFMPEG_MCP_OUTPUT_DIR": "/Users/you/Movies/ffmpeg-mcp-studio" }
        }
      }
    }
    ```

=== "Claude Code"

    ```bash
    claude mcp add ffmpeg-mcp-studio -- uvx ffmpeg-mcp-studio
    ```

=== "Cline"

    ```json
    {
      "mcpServers": {
        "ffmpeg-mcp-studio": {
          "command": "uvx",
          "args": ["ffmpeg-mcp-studio"],
          "timeout": 600,
          "transportType": "stdio"
        }
      }
    }
    ```

=== "From source"

    ```json
    {
      "mcpServers": {
        "ffmpeg-mcp-studio": {
          "command": "uv",
          "args": ["--directory", "/path/to/ffmpeg-mcp-studio", "run", "ffmpeg-mcp-studio"]
        }
      }
    }
    ```

Where each client keeps its config:

| Client | Config location |
| --- | --- |
| Claude Desktop | `claude_desktop_config.json` in `~/Library/Application Support/Claude/` (macOS) or `%APPDATA%\Claude\` (Windows). Settings → Developer → Edit Config |
| Cursor | `.cursor/mcp.json` in your project, or `~/.cursor/mcp.json` for all projects |
| Claude Code | `claude mcp add ffmpeg-mcp-studio -- uvx ffmpeg-mcp-studio` |
| Cline | Cline → MCP Servers → Configure → `cline_mcp_settings.json` |

!!! tip "Long renders"
    Captions and full compositions can take a minute or more. If your client has a tool timeout, raise it (for example `"timeout": 600` in Cline).

## Speech-to-text engines

Captions and transcripts run on your machine with one of two engines:

| | TinyASR | Whisper |
| --- | --- | --- |
| Install | Included | Optional `whisper` extra |
| First download | About 30–40 MB per language group | About 145 MB for `base`, more for larger models |
| Languages | [73](https://github.com/AYMENJD/aioasr/blob/main/aioasr/_languages.py) | About 100, including Nepali, Swahili, Tagalog and Welsh, which TinyASR lacks |
| Model sizes | One | `tiny`, `base`, `small`, `medium`, `large-v3` |

To install both:

```bash
uvx --from "ffmpeg-mcp-studio[whisper]" ffmpeg-mcp-studio
# or
pip install "ffmpeg-mcp-studio[whisper]"
```

In an MCP client config, set the arguments to:

```json
"args": ["--from", "ffmpeg-mcp-studio[whisper]", "ffmpeg-mcp-studio"]
```

`transcribe_audio`, `add_captions` and the composition `captions` block take an `engine`:

- `auto` (default): TinyASR. Whisper is used instead when you set `model_size`, or when it is installed and TinyASR doesn't support the language or can't detect it.
- `tinyasr`: always TinyASR.
- `whisper`: always Whisper, with the `base` model unless you set `model_size`.

!!! note "Upgrading from 0.2"

    Whisper used to be the only engine and is now optional. Calls that set `model_size` need the `whisper` extra.

## Where outputs go

| Setting | Output folder |
| --- | --- |
| `FFMPEG_MCP_OUTPUT_DIR` is set | that folder |
| Installed with `uvx` or `pip` | `~/ffmpeg-mcp-output/` |
| Running from a source checkout | `ffmpeg_mcp/processed_elements/` |

Each tool writes into its own subfolder (`captioned/`, `reframed/`, `compositions/`, `transcripts/` and so on).

## First edits

Restart your client, then try:

> *"Extract 5 evenly spaced frames from `/Users/me/intro.mp4`."*
>
> *"Make a 3-second GIF from `/Users/me/clip.mov` starting at 12s."*
>
> *"Concatenate `a.mp4`, `b.mp4` and `c.mp4` with a 1-second `wipeleft` transition."*
>
> *"Turn `talk.mov` into a Reel with karaoke captions, cut out the pauses, and put `lofi.mp3` quietly underneath."*
>
> *"Make a 15-second beat-synced montage of everything in `~/trip/` to `song.mp3`, starting at the drop at 0:42."*

!!! note
    All paths passed to the tools must be absolute local paths. The first caption run downloads a [speech model](#speech-to-text-engines).
