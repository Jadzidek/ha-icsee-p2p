# Changelog

## 0.2.0

- Require a strong access token for the health endpoint, HLS playlist and every segment request.
- Replace the generic static-file handler with a strict HTTP route allow-list; directory listing and arbitrary file access are disabled.
- Stop an idle capture even when the first playlist never became ready.
- Report `starting` until the first video data is successfully forwarded to FFmpeg.
- Lock capture to SD quality and 7 FPS output.

## 0.1.9

- Add a local `/health` endpoint that does not start video.
- Add native Home Assistant integration support with an HLS camera and bridge status sensor.

## 0.1.8

- Reduce H.264 output from 10 FPS to 7 FPS while keeping 480×540 resolution and x264 ultrafast.
- Match the GOP/keyframe interval to 7 FPS.

## 0.1.7

- Start P2P and FFmpeg only after an HLS playlist request.
- Stop P2P and FFmpeg after 60 seconds without HLS client requests.
