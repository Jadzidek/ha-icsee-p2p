# Changelog

## 0.1.6 — live-stream recovery

- Added a video-frame watchdog independent of controller keepalive traffic.
- Restart the P2P session when no video reaches FFmpeg for 20 seconds, or startup produces no video for 90 seconds.
- Terminate a blocked encoder pipe so a stalled FFmpeg process cannot hold the P2P reader indefinitely.
- Reduced Raspberry Pi transcoding load: 10 FPS, 480×540 output, x264 ultrafast.
- Added no-cache HTTP headers for the live HLS playlist and segments.
- Removed HLS append-list behavior so a restarted session starts with a fresh live playlist.

## 0.1.5 — experimental baseline

- Detect cameras linked to the configured iCSee account when `camera_id` is blank.
- HEVC to H.264 transcoding and HTTP HLS server on port 8099.
