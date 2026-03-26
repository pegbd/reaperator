# reaperator

REAPER DAW project generation system using the Model Context Protocol (MCP).

## ⚠️ REAPER License Notice

> **This project downloads REAPER during the Docker build process.**
>
> REAPER is proprietary software developed and owned by **Cockos Incorporated**.
> REAPER is **not** covered by this project's MIT license.
>
> You must obtain a valid REAPER license from [reaper.fm](https://www.reaper.fm/)
> before using, deploying, or running any portion of this project that involves
> REAPER. This project does not grant any rights to REAPER itself.

## Overview

`reaperator` is a monorepo for generating REAPER `.rpp` project files
programmatically. Headless REAPER runs on a remote Linux server (Digital Ocean
Droplet) inside a Docker container and is controlled by an MCP server that
exposes REAPER operations as tools. Finished `.rpp` files are delivered to a
Windows desktop machine where the user opens them in REAPER for composition.

## Repository Structure

| Directory | Description |
|-----------|-------------|
| `/mcp-server` | Python MCP server exposing REAPER operations as tools |
| `/reaper` | Placeholder for Lua server loop and operations library |
| `/config` | Placeholder for instrument config and recipe JSON files |
| `/docker` | Dockerfile and docker-compose.yml for Droplet deployment |
| `/docs` | Architecture and setup documentation |
| `/tests` | Pytest test suite |

## Quick Start

See [`docs/setup.md`](docs/setup.md) for Droplet provisioning and deployment
instructions.

## License

This project is MIT licensed. See [LICENSE](LICENSE) for details and the
REAPER third-party software notice.
