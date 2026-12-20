# Changelog

## 0.2.1 — camera entity initialization fix

- Initialize both the Home Assistant coordinator and camera base classes so the camera entity gets its stream, token and WebRTC state.

## 0.2.0 — access control and stream lifecycle fixes

- Require a long random token for `/health`, `index.m3u8` and every HLS segment.
- Replace unrestricted static-file serving with an explicit route allow-list; directory listing and arbitrary file reads are disabled.
- Fix idle watchdog so it stops a session even if no valid HLS playlist was ever generated.
- Distinguish `starting` from `streaming`; streaming is reported only after video data reaches FFmpeg.
- Remove the unsupported HD choice and lock the bridge to SD output.

## 0.1.9 — native Home Assistant integration support

- Add a local health endpoint and a HACS-installable Home Assistant integration with an HLS camera and status sensor.
- Keep iCSee credentials only in the add-on configuration.

## 0.1.8 — lower CPU load

- Reduce H.264 output to 7 FPS while keeping 480×540 resolution and x264 ultrafast.
- Match the GOP/keyframe interval to 7 FPS.

## 0.1.7 — on-demand LTE streaming

- Start cloud discovery and the iCSee P2P video session only after a client requests the HLS playlist.
- Stop P2P and FFmpeg after 60 seconds without HLS client requests.
