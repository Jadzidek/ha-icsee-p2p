# Changelog

## 0.1.7 — on-demand LTE streaming

- Keep the local HLS HTTP listener ready without connecting to the camera.
- Start cloud discovery and the iCSee P2P video session only after a client requests `index.m3u8`.
- Track playlist and HLS segment requests as active viewing.
- Stop P2P and FFmpeg after 60 seconds without HLS client requests.
- Automatically start the lightweight listener after Home Assistant boots; this does not start video retrieval.

## 0.1.6 — live-stream recovery

- Added a video-frame watchdog independent of controller keepalive traffic.
- Restart the P2P session when no video reaches FFmpeg for 20 seconds, or startup produces no video for 90 seconds.
- Reduced Raspberry Pi transcoding load: 10 FPS, 480×540, x264 ultrafast.
- Added no-cache HTTP headers for the live HLS playlist and segments.
