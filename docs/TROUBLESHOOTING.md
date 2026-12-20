# Troubleshooting

## `device_id is empty`

This can appear in an early failed attempt before account camera discovery. Look later in the log for `Found N camera(s)` and a successful P2P session. If no camera is discovered, confirm the account in iCSee and verify that the camera is shared with that account.

## Login / cloud authorization errors

Use the iCSee app account credentials, not the camera's local device password or Wi-Fi password. A login endpoint error about a missing authorization token/appKey is not proof that the password is wrong; do not repeatedly retry a different undocumented login flow.

## Camera connects but no image

Look for all of the following in order:

1. Camera discovery and successful cloud authorization.
2. P2P relay connection and media-control response.
3. `Live: Receiving video`.
4. `HEVC: first Annex-B video data received`.
5. FFmpeg identifying the HEVC stream and creating HLS segments plus `index.m3u8`.

A successful login alone does not mean video has arrived. `Could not find codec parameters` / `Output file does not contain any stream` often means FFmpeg was started before usable video data arrived; inspect later log lines before treating the whole session as failed.

## Playlist exists but player cannot open it

The bridge's HTTP server listens on port 8099 and serves the HLS output directory. Confirm the add-on is running, the port is reachable from the client, and the URL is `http://HA_IP:8099/index.m3u8`. A browser may download or display playlist text instead of playing it; use an HLS-capable player. The port has no authentication and must not be exposed publicly.

## Stuttering / low frame rate

HEVC-to-H.264 software transcoding is CPU intensive. Start with `quality: sd`. Review FFmpeg `fps` and `speed` values. If speed stays below 1.0x, the host cannot sustain real-time transcoding at the selected quality.

## Diagnostics to include in an issue

- Home Assistant OS / Supervisor version and CPU architecture.
- Add-on version.
- Camera model and firmware.
- Selected quality (`sd`/`hd`).
- Sanitized log lines around discovery, relay, first video packet and FFmpeg output.

Never attach `options.json`, `login.txt`, account passwords, tokens, session keys or unredacted device identifiers.
