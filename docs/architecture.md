# Architecture

## Overview

`reaperator` is a REAPER DAW project generation system built around the
[Model Context Protocol (MCP)](https://modelcontextprotocol.io/).  An MCP
client (e.g. Claude Desktop) sends tool calls to the Python MCP server, which
translates them into JSON instruction payloads and drops them onto a shared
Docker volume.  A Lua polling loop running inside a headless REAPER Docker
container picks up those payloads, executes the corresponding REAPER
operations, and writes finished `.rpp` project files back to the same volume.

## Components

### GitHub Codespaces — Development Environment

All development happens in GitHub Codespaces.  The Codespace mounts the
repository and provides a Python 3.11+ environment managed by `uv`.

### Digital Ocean Droplet — Production Server

The production environment is a Linux Droplet running Docker and Docker
Compose.  Two services are deployed:

| Service | Description |
|---------|-------------|
| `reaper` | Ubuntu container running headless REAPER via Xvfb |
| `mcp-server` | Python container running the MCP server |

### Docker Volume — Shared Instruction Queue

A named Docker volume (`reaper_output`) acts as a file-based instruction
queue and output directory:

- The MCP server **writes** JSON payload files to the volume.
- The Lua polling loop **reads** and deletes those files, executes the
  operations, and **writes** finished `.rpp` files back to the volume.

### MCP Server (`/mcp-server`)

A Python package built with the [MCP SDK](https://github.com/modelcontextprotocol/python-sdk).
It exposes REAPER operations as MCP tools (e.g. `create_project`, `add_track`,
`add_instrument`).  Tool names are `snake_case` in Python.

### Lua Server Loop (`/reaper/server.lua`)

Runs inside the REAPER process.  Polls the shared volume for `.json` files,
dispatches to the matching `PascalCase` operation function in
`operations.lua`, and deletes the instruction file on success.

### Lua Operations Library (`/reaper/operations.lua`)

Named functions (e.g. `CreateProject`, `AddTrack`) that call the REAPER C++
API via the Lua bindings bundled with REAPER.

### Configuration (`/config`)

- `instrument_config.json` — maps instrument keys to VST names and preset
  paths.
- `recipes/*.json` — named sequences of operations for musical forms
  (sonata, rondo, etc.).

## Data Flow

```
MCP Client
    │  tool call (stdio / SSE)
    ▼
mcp-server container
    │  writes JSON payload to shared volume
    ▼
/reaperator/io/output/<uuid>.json
    │  Lua polling loop reads & deletes
    ▼
reaper container  (headless REAPER + server.lua)
    │  executes REAPER API calls
    ▼
/reaperator/io/output/<project>.rpp
    │  transferred to Windows desktop
    ▼
User opens .rpp in REAPER for composition
```

## `.rpp` Delivery to Windows Desktop

Finished project files accumulate in the `/reaperator/io/output` volume.
They can be delivered to the Windows machine via:

- `scp` / `rsync` from the Droplet
- A mounted network share
- Any other file-transfer method convenient to the user

<!-- TODO: document the preferred delivery method once decided -->

## Adding New Instruments

1. Add an entry to `config/instrument_config.json` with a unique instrument
   key, the VST plugin name, and the preset path as it appears inside the
   container.
2. Implement the loading logic in `reaper/operations.lua` →
   `AddInstrument`.
3. Document the new key in this file.

<!-- TODO: list instruments as they are added -->

## Adding Musical Form Recipes

1. Create a new file under `config/recipes/<form_name>.json` defining the
   ordered list of operations and parameters for the musical form.
2. Ensure the `apply_recipe` Lua operation can load and execute the new
   recipe.
3. Document the form here.

<!-- TODO: list recipes as they are added -->
