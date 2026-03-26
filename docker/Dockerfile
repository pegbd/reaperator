# syntax=docker/dockerfile:1

# ─────────────────────────────────────────────────────────────────────────────
# Base image: Ubuntu (LTS)
# ─────────────────────────────────────────────────────────────────────────────
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    xvfb \
    libxtst6 \
    libxrender1 \
    libxi6 \
    && rm -rf /var/lib/apt/lists/*

# ─────────────────────────────────────────────────────────────────────────────
# REAPER installation
#
# PLACEHOLDER — Replace the block below with the official REAPER Linux build
# download and silent install commands.
#
# Steps to implement:
#   1. Visit https://www.reaper.fm/download.php and obtain the direct download
#      URL for the latest Linux x86_64 tarball.
#   2. Use `curl -L <url> -o /tmp/reaper.tar.xz` to fetch it.
#   3. Extract and run the install script:
#        tar -xf /tmp/reaper.tar.xz -C /tmp && \
#        /tmp/reaper_linux_x86_64/install-reaper.sh --install /opt/reaper \
#            --integrate-desktop
#   4. Remove the temporary archive.
#
# ⚠️  REAPER LICENSE NOTICE:
#   REAPER is proprietary software by Cockos Incorporated and is NOT covered
#   by this project's MIT license.  You (the end user) are responsible for
#   obtaining a valid REAPER license from https://www.reaper.fm/ before
#   running this container in production.
# ─────────────────────────────────────────────────────────────────────────────
# RUN curl -L "https://www.reaper.fm/files/x.y/reaper_linux_x86_64.tar.xz" \
#         -o /tmp/reaper.tar.xz && \
#     tar -xf /tmp/reaper.tar.xz -C /tmp && \
#     /tmp/reaper_linux_x86_64/install-reaper.sh --install /opt/reaper \
#         --integrate-desktop && \
#     rm -rf /tmp/reaper.tar.xz /tmp/reaper_linux_x86_64

# ─────────────────────────────────────────────────────────────────────────────
# Copy Lua scripts and config into the container
# ─────────────────────────────────────────────────────────────────────────────
WORKDIR /reaperator

COPY reaper/ ./reaper/
COPY config/  ./config/

# ─────────────────────────────────────────────────────────────────────────────
# Output volume — finished .rpp files are written here
# ─────────────────────────────────────────────────────────────────────────────
VOLUME ["/reaperator/io/output"]

# ─────────────────────────────────────────────────────────────────────────────
# Default command: run REAPER headlessly via Xvfb
# Update once the REAPER install path is confirmed.
# ─────────────────────────────────────────────────────────────────────────────
CMD ["bash", "-c", "Xvfb :99 -screen 0 1024x768x24 & DISPLAY=:99 /opt/reaper/reaper -nosplash -noplugs -headless"]
