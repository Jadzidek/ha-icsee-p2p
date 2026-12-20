# iCSee P2P Bridge — Home Assistant app

This folder is the installable Home Assistant app/add-on. See the repository root `README.md` for setup, security, limitations and troubleshooting.

The app accepts the iCSee account credentials through Home Assistant options, discovers the first camera if `camera_id` is blank, receives live HEVC over the vendor P2P relay, transcodes to H.264 and writes HLS files under `/share/xmplayer_p2p`. The embedded HTTP server serves that directory on TCP 8099.

Experimental baseline: version 0.1.5. The HLS HTTP endpoint is unauthenticated; keep it on a trusted LAN and never port-forward it to the Internet.
