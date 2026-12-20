# iCSee P2P Bridge for Home Assistant

Experimental Home Assistant OS app that connects to iCSee/XM cameras through the vendor cloud account, receives the P2P HEVC stream, transcodes it to H.264, and publishes HLS over HTTP on port 8099.

**On-demand LTE mode (0.1.7):** the local HTTP listener starts with Home Assistant, but no camera discovery, cloud login or video relay runs while idle. The first `GET /index.m3u8` request starts camera discovery and P2P video. Playlist and segment requests keep the stream active. After 60 seconds without HLS client requests, the P2P session and FFmpeg are stopped. Verify the behavior with the actual Home Assistant player because frontends may continue polling while a dashboard remains open.

See the Polish [README](README.md) for installation, configuration, security notes and limitations. The P2P transport is derived from [ddev-io/icsee-p2p-camera-client](https://github.com/ddev-io/icsee-p2p-camera-client) (MIT), fetched at a pinned upstream commit during the add-on image build.
