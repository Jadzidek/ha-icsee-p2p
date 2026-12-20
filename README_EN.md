# iCSee P2P Bridge for Home Assistant

Experimental Home Assistant OS app that connects to iCSee/XM cameras through the vendor cloud account, receives the P2P HEVC stream, transcodes it to H.264, and publishes HLS over HTTP on port 8099.

**Version 0.1.6 changes:** the 0.1.5 log showed the H.264 encoder falling behind and the live preview becoming stale. The new build uses a lighter 10 FPS / 480×540 / x264 ultrafast profile and a video-frame watchdog. It reconnects the P2P session after 20 seconds without successfully forwarded video, or after 90 seconds without the first video frame. This recovery logic still needs confirmation on the target Raspberry Pi.

See the Polish [README](README.md) for installation, configuration, security notes and limitations. The P2P transport is derived from [ddev-io/icsee-p2p-camera-client](https://github.com/ddev-io/icsee-p2p-camera-client) (MIT), fetched at a pinned upstream commit during the add-on image build.
