# Changelog

## 0.1.9 — native Home Assistant integration support

- Add a local \`/health\` endpoint that reports idle/streaming state and output profile without requesting video.
- Add a HACS-installable Home Assistant integration with a config flow, HLS camera entity and bridge status sensor.
- Keep iCSee credentials only in the add-on configuration; the integration stores only bridge host and port.

## 0.1.8 — lower CPU load

- Reduce H.264 output from 10 FPS to 7 FPS while keeping 480×540 resolution and x264 ultrafast.
- Match the GOP/keyframe interval to 7 FPS (\`-g 14\`, \`-keyint_min 7\`) for approximately 2-second HLS segments.

## 0.1.7 — on-demand LTE streaming

- Keep the local HLS HTTP listener ready without connecting to the camera.
- Start cloud discovery and the iCSee P2P video session only after a client requests \`index.m3u8\`.
- Track playlist and HLS segment requests as active viewing.
- Stop P2P and FFmpeg after 60 seconds without HLS client requests.
- Automatically start the lightweight listener after Home Assistant boots; this does not start video retrieval.

## 0.1.6 — live-stream recovery

- Added a video-frame watchdog independent of controller keepalive traffic.
- Restart the P2P session when no video reaches FFmpeg for 20 seconds, or startup produces no video for 90 seconds.
- Reduced Raspberry Pi transcoding load: 10 FPS, 480×540, x264 ultrafast.
- Added no-cache HTTP headers for the live HLS playlist and segments.
