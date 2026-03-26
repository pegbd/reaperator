# Setup Guide

This guide covers provisioning a Digital Ocean Droplet and deploying the
`reaperator` stack.

## Prerequisites

- A Digital Ocean account with API access
- A valid REAPER license (see [reaper.fm](https://www.reaper.fm/))
- An SSH key pair whose public key is added to your Droplet
- Docker and Docker Compose v2 installed on the Droplet
- The following GitHub repository secrets configured (used by the deploy
  workflow):
  - `DROPLET_IP` — public IP address of the Droplet
  - `SSH_PRIVATE_KEY` — private SSH key with access to the Droplet

---

## 1. Provision the Droplet

1. Log in to [cloud.digitalocean.com](https://cloud.digitalocean.com/).
2. Create a new Droplet:
   - **Image:** Ubuntu 24.04 LTS
   - **Size:** at minimum 2 vCPUs / 4 GB RAM (REAPER is memory-intensive)
   - **Region:** choose one close to you
   - **Authentication:** add your SSH public key
3. Note the Droplet's public IP address.

---

## 2. Install Docker on the Droplet

SSH into the Droplet and run:

```bash
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
# Log out and back in for the group change to take effect
```

Verify:

```bash
docker --version
docker compose version
```

---

## 3. Configure REAPER

Before building the Docker image, you must supply the REAPER Linux installer.
Edit `docker/Dockerfile` and uncomment + update the `RUN curl …` block with
the correct download URL from [reaper.fm/download.php](https://www.reaper.fm/download.php).

> ⚠️ REAPER is proprietary software.  Ensure you have a valid license before
> proceeding.

---

## 4. Configure Environment Variables

Copy the example env file and fill in your values:

```bash
cp mcp-server/.env.example mcp-server/.env
# Edit mcp-server/.env
```

---

## 5. Deploy via GitHub Actions (recommended)

Push to `main` to trigger the `deploy.yml` workflow.  The workflow:

1. SSHes into the Droplet using `DROPLET_IP` and `SSH_PRIVATE_KEY` secrets.
2. Pulls the latest code.
3. Runs `docker compose -f docker/docker-compose.yml up --build -d`.

Ensure both repository secrets are set under
**Settings → Secrets and variables → Actions**.

---

## 6. Manual Deployment

If you prefer to deploy manually:

```bash
ssh user@<DROPLET_IP>
cd /opt/reaperator   # or wherever you cloned the repo
git pull
docker compose -f docker/docker-compose.yml up --build -d
```

---

## 7. Verify the Deployment

```bash
docker compose -f docker/docker-compose.yml ps
docker compose -f docker/docker-compose.yml logs mcp-server
docker compose -f docker/docker-compose.yml logs reaper
```

The MCP server should be listening on the port defined in your `.env` file.

---

## Teardown

```bash
docker compose -f docker/docker-compose.yml down -v
```

> The `-v` flag removes the named volume — **this will delete all generated
> `.rpp` files** that have not yet been transferred to your Windows machine.
