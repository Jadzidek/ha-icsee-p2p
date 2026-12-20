# iCSee P2P Bridge for Home Assistant

Experimental Home Assistant OS add-on that connects to iCSee/XM cameras through the vendor cloud account, receives the P2P HEVC stream, transcodes it to H.264 with FFmpeg, and publishes HLS over HTTP on port 8099.

**Test status:** the target setup (Home Assistant OS on Raspberry Pi and an iCSee X6C-WEQ) successfully discovered the camera, authenticated, received 640×720 HEVC at 15 FPS, transcoded to H.264 and wrote an HLS playlist and segments. Long-duration stability and playback by every Home Assistant frontend are not yet certified.

See the Polish [README](README.md) for installation, configuration, security notes and limitations. The P2P transport is derived from [ddev-io/icsee-p2p-camera-client](https://github.com/ddev-io/icsee-p2p-camera-client) (MIT), fetched at a pinned upstream commit during the add-on image build.
