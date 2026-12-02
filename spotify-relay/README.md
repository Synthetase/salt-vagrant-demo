# spotify-relay

Listen to Spotify from a network that blocks it, without installing anything
locally. A Chrome instance runs on a host you control with the official Spotify
web player open; its screen and audio are streamed to your browser over plain
HTTPS/WebSockets on your own domain, gated by Cloudflare Access.

```
work browser ──HTTPS──> Cloudflare edge ──Access policy──> Tunnel ──> cloudflared ──> Chrome (open.spotify.com)
                        (login + MFA)                      (outbound only)            (private Docker network)
```

This directory is self-contained and unrelated to the rest of the repository it
currently sits in. To move it: copy the directory, or
`git subtree split --prefix=spotify-relay -b spotify-relay-only`.

## Requirements

- A Linux **amd64** host with Docker and ~2 GB free RAM (home machine or VPS).
  ARM hosts (Raspberry Pi, Oracle Ampere free tier) will not work: the image
  ships Google Chrome, which is needed for Widevine DRM and is amd64-only here.
- A domain on Cloudflare (free plan) and a Cloudflare Zero Trust org (free up to 50 users).
- Spotify account (Free works in the web player; Premium removes ads).

## Setup

### 1. Create the tunnel

Zero Trust dashboard → **Networks → Tunnels → Create a tunnel → Cloudflared**.
Name it, choose Docker, and copy the token out of the shown command.

```sh
cp .env.example .env    # paste the token into TUNNEL_TOKEN
```

### 2. Create the Access application BEFORE adding the hostname

Doing this first means the hostname is never reachable unauthenticated.

Zero Trust → **Access → Applications → Add → Self-hosted**:

- Application domain: `music.example.com` (your choice)
- Session duration: e.g. 8–12 hours
- Policy: **Allow**, Include → *Emails* → your address only
- Add a Require rule for MFA / a hardware key if your identity provider
  supports it (GitHub or Google login as IdP is better than email one-time PIN)

Copy the application's **AUD tag** from its overview page.

### 3. Add the public hostname to the tunnel

Tunnel → **Public hostname → Add**:

- Hostname: `music.example.com`
- Service: `HTTP` → `player:3000`
- Additional application settings → **Access** → enable *Protect with Access*
  and select the application from step 2.

That last toggle makes `cloudflared` itself reject any request without a valid
Access JWT, so the origin stays closed even if the Access application is later
deleted or misconfigured at the edge.

### 4. Start

```sh
docker compose up -d
```

Open `https://music.example.com`, pass the Access login, and sign in to Spotify
inside the remote browser once. The login persists in the `player-config`
volume. Do this first login from a trusted network, not the corporate one.

## Using it

- Click once in the page to start audio (browser autoplay rule).
- The streaming sidebar has audio/video quality settings. Lowering the video
  frame rate and bitrate saves a lot of bandwidth, since you only need the audio.
- Media keys do not pass through; use the on-screen controls.

## Security notes

- No host ports are published; do not add `ports:` to the compose file.
- The remote Chrome holds a logged-in Spotify session. Anyone who gets past
  Access gets that session, so keep the Access policy to a single identity
  with MFA.
- Chrome in this image runs with `--no-sandbox` inside the container. Use it
  only for Spotify; the `--app` window has no address bar to discourage
  general browsing, but it is not a hard lockdown.
- Keep images current: `docker compose pull && docker compose up -d`.
- On a network with TLS inspection, the network operator can see the traffic
  to your hostname. Check your employer's acceptable-use policy.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| Hostname blocked at work | New domains are often "uncategorised" by corporate proxies; try a subdomain of an older domain |
| Page loads, black screen / no stream | WebSockets blocked or broken by the corporate proxy |
| "Playback of protected content is not enabled" | Host is not amd64, or Chrome was swapped for Chromium |
| Spotify asks to log in again | `player-config` volume was removed |
| Choppy audio | Lower video quality in the sidebar; check host CPU |
