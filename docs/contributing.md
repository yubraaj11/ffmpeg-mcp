---
title: "Contributing"
description: "How to set up ffmpeg-mcp-studio for development, run the tests, add a new FFmpeg tool to the MCP server and publish a release."
---

# Contributing

Contributions are welcome. [Open an issue](https://github.com/yubraaj11/ffmpeg-mcp-studio/issues) for bugs and ideas.

## Development setup

```bash
git clone https://github.com/yubraaj11/ffmpeg-mcp-studio.git
cd ffmpeg-mcp-studio
uv sync --frozen
```

Before opening a PR, run the linter and tests:

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

## Project layout

```
ffmpeg_mcp/
├── main.py              # MCP server entry point, registers all tools
├── services/            # one module per tool
├── core/                # paths, probing, ffmpeg runner, text rendering, styles, transcription, beats
├── effects/             # filter builders: reframe, speed, zoom, color, audio, text
├── composition/         # timeline models, multi-stage renderer, preset recipes
├── utils/               # validation decorators and helpers
├── assets/fonts/        # bundled OFL font for titles and captions
├── configs/             # coloured logging setup
└── exceptions/          # structured error messages
tests/                   # pytest suite on synthetic media
docs/                    # this site
server.json              # MCP Registry manifest
```

Single-effect tools and the composition renderer share the filter builders in `effects/`, so each effect has one implementation.

## Adding a tool

1. Write a function in `ffmpeg_mcp/services/your_tool.py`. Its docstring and type hints become the tool description the model sees, so make them clear.
2. Export it from `ffmpeg_mcp/services/__init__.py`.
3. Register it in `main.py` with `mcp.tool(name_or_fn=your_tool)`.
4. Add a test under `tests/` and a row to the matching page in `docs/tools/`.

## Working on the docs

The site is built with [MkDocs Material](https://squidfunk.github.io/mkdocs-material/):

```bash
uv run --group docs mkdocs serve
```

Then open <http://127.0.0.1:8000>. Pushes to `main` that touch `docs/` or `mkdocs.yml` deploy the site to GitHub Pages.

## Releasing (maintainers)

1. Bump `version` in `pyproject.toml` and both `version` fields in `server.json`.
2. Merge to `main`, then tag: `git tag v0.2.0 && git push origin v0.2.0`.
3. The **Release** workflow checks the versions match, builds, publishes to PyPI (using the `PYPI_API_TOKEN` secret) and then to the MCP Registry.
