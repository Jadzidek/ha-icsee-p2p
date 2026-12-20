# Changelog

## 0.1.6

- Watch for a stalled video feed and reconnect the P2P camera session.
- Restart the encoder if a pipe write blocks.
- Use a lower-latency, lower-CPU H.264 profile (10 FPS, 480×540, x264 ultrafast).
- Prevent HTTP caching of the HLS live playlist.

## 0.1.5

- Experimental iCSee/XM P2P to HLS bridge.
- Discover the first camera assigned to the account.
- HEVC to H.264 transcoding with FFmpeg.
