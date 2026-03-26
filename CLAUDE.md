# CLAUDE.md

This file is read by Claude Code at the start of every development session.

## Architecture

`reaperator` is a REAPER DAW project generation system using the Model Context
Protocol (MCP). The full data flow is:

```
GitHub Codespaces (development)
        │
        ▼
MCP Client (e.g. Claude Desktop / any MCP host)
        │  MCP tool calls (stdio or SSE)
        ▼
/mcp-server  ── Python MCP server ──► writes JSON payloads to shared volume
                                               │
                                               ▼
                                    /reaperator/io/output  (Docker volume)
                                               │
                                               ▼
                              /reaper/server.lua  (Lua polling loop)
                                               │ REAPER C++ API
                                               ▼
                                    Headless REAPER process
                                               │  writes .rpp files
                                               ▼
                                    /reaperator/io/output (same volume)
                                               │  delivered to
                                               ▼
                              Windows Desktop – user opens .rpp in REAPER
```

The MCP server and headless REAPER run as separate Docker services on a
Digital Ocean Droplet, sharing a named volume.

## Directory Roles

| Path | Role |
|------|------|
| `/mcp-server` | Python MCP server. Exposes REAPER operations as MCP tools. Writes JSON payloads to the shared volume for the Lua server to pick up. |
| `/reaper` | Lua scripts: `server.lua` (polling loop) and `operations.lua` (named operation functions). **No Lua files are generated** — implement manually. |
| `/config` | `instrument_config.json` and recipe JSON files. **No JSON files are generated** — populate manually. |
| `/docker` | `Dockerfile` (Ubuntu + headless REAPER) and `docker-compose.yml` (two services + shared volume). |
| `/docs` | `architecture.md` and `setup.md`. |
| `/tests` | Pytest test suite for the MCP server. |

## Key Conventions

- **MCP tool names** are `snake_case` in Python (e.g. `create_project`,
  `add_track`).
- **Lua operation names** are `PascalCase` (e.g. `CreateProject`, `AddTrack`).
- **Instrument keys** must match *exactly* between `instrument_config.json`
  and the values passed in MCP tool calls. A mismatch will cause a runtime
  error in the Lua layer.
- All tool configuration (ruff, black, mypy, pytest) lives in `pyproject.toml`
  — no separate config files.
- Dependencies are managed via `uv` and `pyproject.toml`. Do not create or
  edit `requirements.txt`.

## Build Status

| Component | Status |
|-----------|--------|
| `/mcp-server` | 🟡 Scaffolded — tool stubs present, no implementation |
| `/reaper` | 🔴 Placeholder only — Lua files not yet written |
| `/config` | 🔴 Placeholder only — JSON files not yet created |
| `/docker` | 🟡 Scaffolded — REAPER install step is a placeholder |
| `/docs` | 🟡 Scaffolded — sections present |
| `/tests` | 🔴 Placeholder only — one skipped test |
| CI workflow | 🟢 Configured |
| Deploy workflow | 🟢 Configured |
