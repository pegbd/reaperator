"""Reaperator MCP server — exposes headless REAPER operations as MCP tools.

The server communicates with a Lua polling loop running inside a Docker
container by writing JSON payloads to a shared volume
(``REAPER_VOLUME_PATH``).  The Lua loop picks up each payload, executes the
corresponding operation via the REAPER C++ API, and writes the finished
``.rpp`` file back to the same volume.

Environment variables (see ``.env.example``):
    MCP_SERVER_PORT: TCP port for the MCP server (default: 8000).
    REAPER_VOLUME_PATH: Absolute path to the shared Docker volume.
"""

from __future__ import annotations

import asyncio
import json
import os
import uuid
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

REAPER_VOLUME_PATH = Path(os.getenv("REAPER_VOLUME_PATH", "/reaperator/io/output"))


def _write_instruction(operation: str, params: dict[str, object]) -> Path:
    """Write a JSON instruction payload to the shared volume queue.

    The file name encodes a random UUID so that concurrent calls do not
    collide.  The Lua polling loop deletes each file after processing it.

    Args:
        operation: The PascalCase Lua operation name (e.g. ``"CreateProject"``).
        params: Operation parameters forwarded verbatim to Lua.

    Returns:
        The path of the instruction file that was written.
    """
    payload = {"operation": operation, "params": params}
    instruction_path = REAPER_VOLUME_PATH / f"{uuid.uuid4()}.json"
    REAPER_VOLUME_PATH.mkdir(parents=True, exist_ok=True)
    instruction_path.write_text(json.dumps(payload, indent=2))
    return instruction_path


# ---------------------------------------------------------------------------
# MCP server setup
# ---------------------------------------------------------------------------

app = Server("reaperator")


@app.list_tools()  # type: ignore[no-untyped-call, untyped-decorator]
async def list_tools() -> list[Tool]:
    """Return the list of tools exposed by this MCP server."""
    return [
        Tool(
            name="create_project",
            description=(
                "Create a new REAPER project file (.rpp) on the server. "
                "Returns the path of the generated file within the output volume."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "project_name": {
                        "type": "string",
                        "description": "Base name for the .rpp file (no extension).",
                    },
                    "tempo": {
                        "type": "number",
                        "description": "Project tempo in BPM.",
                    },
                    "time_signature_numerator": {
                        "type": "integer",
                        "description": "Top number of the time signature (e.g. 4).",
                    },
                    "time_signature_denominator": {
                        "type": "integer",
                        "description": "Bottom number of the time signature (e.g. 4).",
                    },
                },
                "required": ["project_name"],
            },
        ),
        Tool(
            name="add_track",
            description=(
                "Add a new track to the current REAPER project. "
                "The track can be named and assigned a colour."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "track_name": {
                        "type": "string",
                        "description": "Display name of the new track.",
                    },
                    "colour": {
                        "type": "string",
                        "description": (
                            "Optional HTML hex colour string for the track "
                            "(e.g. '#ff0000')."
                        ),
                    },
                },
                "required": ["track_name"],
            },
        ),
        Tool(
            name="add_instrument",
            description=(
                "Insert a VST instrument on the specified track using an "
                "instrument key defined in instrument_config.json. "
                "The key must match exactly."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "track_name": {
                        "type": "string",
                        "description": "Name of the track to add the instrument to.",
                    },
                    "instrument_key": {
                        "type": "string",
                        "description": (
                            "Key from instrument_config.json that maps to a "
                            "VST name and preset path."
                        ),
                    },
                },
                "required": ["track_name", "instrument_key"],
            },
        ),
        Tool(
            name="add_midi_item",
            description=(
                "Add a MIDI item to a track at the specified position and " "duration."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "track_name": {
                        "type": "string",
                        "description": "Name of the target track.",
                    },
                    "position": {
                        "type": "number",
                        "description": "Start position of the MIDI item in seconds.",
                    },
                    "length": {
                        "type": "number",
                        "description": "Duration of the MIDI item in seconds.",
                    },
                    "notes": {
                        "type": "array",
                        "description": (
                            "List of MIDI note objects, each with keys: "
                            "pitch (int 0-127), velocity (int 0-127), "
                            "start (float, seconds), end (float, seconds)."
                        ),
                        "items": {"type": "object"},
                    },
                },
                "required": ["track_name", "position", "length"],
            },
        ),
        Tool(
            name="save_project",
            description=(
                "Save the current REAPER project to a .rpp file in the "
                "output volume. Returns the output file path."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "project_name": {
                        "type": "string",
                        "description": (
                            "Base name for the saved .rpp file (no extension)."
                        ),
                    },
                },
                "required": ["project_name"],
            },
        ),
        Tool(
            name="apply_recipe",
            description=(
                "Apply a named recipe (a pre-defined sequence of REAPER "
                "operations for a musical form such as 'sonata' or 'rondo') "
                "to the current project. Recipe definitions live in "
                "/config/recipes/."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "recipe_name": {
                        "type": "string",
                        "description": (
                            "Name of the recipe file (without .json extension) "
                            "from the /config/recipes/ directory."
                        ),
                    },
                    "params": {
                        "type": "object",
                        "description": (
                            "Optional parameter overrides forwarded to the "
                            "recipe operations."
                        ),
                    },
                },
                "required": ["recipe_name"],
            },
        ),
    ]


@app.call_tool()  # type: ignore[untyped-decorator]
async def call_tool(name: str, arguments: dict[str, object]) -> list[TextContent]:
    """Dispatch an MCP tool call.

    Each tool writes a JSON instruction payload to the shared volume and
    returns immediately.  The Lua polling loop running inside the REAPER
    Docker container picks up the payload asynchronously.

    Args:
        name: The snake_case tool name (matches a key in ``list_tools``).
        arguments: Tool arguments as supplied by the MCP client.

    Returns:
        A single ``TextContent`` item describing the queued instruction.

    Raises:
        ValueError: If ``name`` does not match any known tool.
    """
    operation_map: dict[str, str] = {
        "create_project": "CreateProject",
        "add_track": "AddTrack",
        "add_instrument": "AddInstrument",
        "add_midi_item": "AddMidiItem",
        "save_project": "SaveProject",
        "apply_recipe": "ApplyRecipe",
    }

    if name not in operation_map:
        raise ValueError(f"Unknown tool: {name!r}")

    instruction_path = _write_instruction(operation_map[name], arguments)
    return [
        TextContent(
            type="text",
            text=(
                f"Instruction queued: operation={operation_map[name]!r}, "
                f"file={instruction_path}"
            ),
        )
    ]


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


async def main() -> None:
    """Run the MCP server over stdio."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options(),
        )


if __name__ == "__main__":
    asyncio.run(main())
